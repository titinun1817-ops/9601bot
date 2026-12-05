"""to_capcut.py <project_dir> <out_root> <draft_name>
Convert a 9601 Cut project (.cutproj.json) into a CapCut desktop draft folder (pycapcut 0.0.4).

- footage / images  -> video segments (zoom keys -> uniform_scale keyframes)
- g_*.webm overlays -> ProRes 4444 .mov with alpha (CapCut keeps the transparency)
- shapes + logos    -> full-frame transparent PNGs (no positioning math in CapCut)
- text              -> native CapCut text (editable), *accent* markers stripped
- audio             -> audio segments with volume + fades
Material paths are written as __DRAFT_DIR__/media/...; the install scripts swap in the real folder.
"""
import hashlib, json, os, re, shutil, subprocess, sys

import pycapcut as cc
from PIL import Image, ImageDraw

PROJ, OUT_ROOT, NAME = sys.argv[1:4]
J = json.load(open(os.path.join(PROJ, "project.cutproj.json")))
W, H = J["width"], J["height"]
DRAFT = os.path.join(OUT_ROOT, NAME)
MED = os.path.join(DRAFT, "media")
if os.path.exists(DRAFT):
    shutil.rmtree(DRAFT)
os.makedirs(MED)
MEDIA = {m["id"]: m for m in J["media"]}
US = 1_000_000
TOKEN = "__DRAFT_DIR__"


def us(t):
    return int(round(t * US))


def hex2rgb(h, default=(1, 1, 1)):
    h = (h or "").lstrip("#")
    if len(h) != 6:
        return default
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def css_rgba(s):
    m = re.match(r"rgba?\(([^)]+)\)", s or "")
    if not m:
        return None
    p = [float(v) for v in m.group(1).split(",")]
    return (p[0] / 255, p[1] / 255, p[2] / 255), (p[3] if len(p) > 3 else 1.0)


# ---------- media ----------
mat_cache = {}


def video_mat(name):
    if name in mat_cache:
        return mat_cache[name]
    src = os.path.join(PROJ, "media", name)
    if name.startswith("g_") and name.endswith(".webm"):
        dst = os.path.join(MED, name[:-5] + ".mov")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-c:v", "libvpx-vp9", "-i", src, "-c:v", "prores_ks", "-profile:v", "4",
                        "-pix_fmt", "yuva444p10le", "-alpha_bits", "8", "-qscale:v", "24", "-vendor", "apl0", "-an", dst], check=True)
    else:
        dst = os.path.join(MED, name)
        shutil.copy(src, dst)
    m = cc.VideoMaterial(dst)
    mat_cache[name] = m
    return m


def audio_mat(name):
    if name in mat_cache:
        return mat_cache[name]
    dst = os.path.join(MED, name)
    shutil.copy(os.path.join(PROJ, "media", name), dst)
    m = cc.AudioMaterial(dst)
    mat_cache[name] = m
    return m


def png_mat(key, draw_fn):
    h = hashlib.md5(json.dumps(key, sort_keys=True).encode()).hexdigest()[:8]
    name = f"{key[0]}_{h}.png"
    if name in mat_cache:
        return mat_cache[name]
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fn(im)
    dst = os.path.join(MED, name)
    im.save(dst, optimize=True)
    m = cc.VideoMaterial(dst)
    mat_cache[name] = m
    return m


def draw_shape(c):
    sh, tr = c["shape"], c["transform"]
    sc = tr.get("scale", 1)
    w, h = sh["w"] * sc, sh["h"] * sc
    cx, cy = tr["x"] * W, tr["y"] * H
    op = tr.get("opacity", 1)

    def fn(im):
        S = 2  # supersample for smooth edges
        big = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        box = [(cx - w / 2) * S, (cy - h / 2) * S, (cx + w / 2) * S, (cy + h / 2) * S]
        fill = tuple(int(v * 255) for v in hex2rgb(sh.get("fill"))) + (int(255 * op),) if sh.get("fill") else None
        sw = sh.get("strokeWidth", 0) * S
        stroke = tuple(int(v * 255) for v in hex2rgb(sh.get("stroke"))) + (int(255 * op),) if sw else None
        if sh["type"] == "ellipse":
            d.ellipse(box, fill=fill, outline=stroke, width=int(sw))
        else:
            r = min(sh.get("radius", 0) * sc * S, (box[2] - box[0]) / 2, (box[3] - box[1]) / 2)
            d.rounded_rectangle(box, radius=r, fill=fill, outline=stroke, width=int(sw))
        im.alpha_composite(big.resize((W, H), Image.LANCZOS))
    return fn


def draw_image(c, m):
    tr = c["transform"]
    src = Image.open(os.path.join(PROJ, "media", m["name"])).convert("RGBA")
    fit = min(W / src.width, H / src.height)
    k = fit * tr.get("scale", 1)
    sz = (max(1, round(src.width * k)), max(1, round(src.height * k)))

    def fn(im):
        lg = src.resize(sz, Image.LANCZOS)
        if tr.get("opacity", 1) < 1:
            a = lg.getchannel("A").point(lambda v: int(v * tr["opacity"]))
            lg.putalpha(a)
        im.alpha_composite(lg, (round(tr["x"] * W - sz[0] / 2), round(tr["y"] * H - sz[1] / 2)))
    return fn


# ---------- build ----------
sf = cc.ScriptFile(W, H, J.get("fps", 30))
FADE_IN = getattr(cc.TextIntro, "渐显", None)
FADE_OUT = getattr(cc.TextOutro, "渐隐", None)
stats = {}

for ti, t in enumerate(J["tracks"]):
    clips = sorted(t["clips"], key=lambda c: c["start"])
    if not clips:
        continue
    tname = t["name"]
    is_audio = t["type"] == "audio"
    has_text = any(c.get("kind") != "shape" and "text" in c for c in clips) if t["type"] == "text" else False
    if is_audio:
        ttype = cc.TrackType.audio
    elif has_text:
        ttype = cc.TrackType.text
    else:
        ttype = cc.TrackType.video
    sf.add_track(ttype, tname, mute=bool(t.get("muted")), relative_index=ti)
    for c in clips:
        st = us(c["start"])
        if "out" in c:
            dur = us(c["out"] - c["in"])
        else:
            dur = us(c["duration"])
        if dur <= 0:
            continue
        rng = cc.Timerange(st, dur)
        m = MEDIA.get(c.get("media"))
        if is_audio:
            mat = audio_mat(m["name"])
            src_in = us(c.get("in", 0))
            dur = min(dur, mat.duration - src_in)
            seg = cc.AudioSegment(mat, cc.Timerange(st, dur), source_timerange=cc.Timerange(src_in, dur), volume=c.get("volume", 1))
            fi, fo = us(c.get("fadeIn", 0)), us(c.get("fadeOut", 0))
            if fi or fo:
                seg.add_fade(fi, fo)
        elif c.get("kind") == "shape":
            seg = cc.VideoSegment(png_mat(("shape", c["shape"], c["transform"]), draw_shape(c)), rng)
        elif m and m["type"] == "image":
            seg = cc.VideoSegment(png_mat(("img", m["name"], c["transform"]), draw_image(c, m)), rng)
        elif m:
            mat = video_mat(m["name"])
            src_in = us(c.get("in", 0))
            dur = min(dur, mat.duration - src_in)
            seg = cc.VideoSegment(mat, cc.Timerange(st, dur), source_timerange=cc.Timerange(src_in, dur),
                                  volume=c.get("volume", 1) if c.get("volume") is not None else 1)
            for k in (c.get("keys") or {}).get("transform.scale", []):
                seg.add_keyframe(cc.KeyframeProperty.uniform_scale, min(us(k["t"]), dur), k["v"])
        else:  # text
            s, tr = c.get("style", {}), c.get("transform", {})
            raw = c["text"]
            all_accent = bool(re.fullmatch(r"\s*\*[^*]+\*\s*", raw))
            txt = raw.replace("*", "")
            color = hex2rgb(s.get("accent", "#FF2B2B")) if all_accent else hex2rgb(s.get("color", "#ffffff"))
            px = s.get("size", 48) * tr.get("scale", 1)
            style = cc.TextStyle(size=round(px / 9, 2), bold=s.get("weight", 400) >= 600, color=color,
                                 alpha=tr.get("opacity", 1),
                                 align={"left": 0, "center": 1, "right": 2}.get(s.get("align", "center"), 1),
                                 line_spacing=0)
            border = cc.TextBorder(color=hex2rgb(s.get("stroke"), (0, 0, 0)), width=min(100, 8 * s["strokeWidth"])) if s.get("strokeWidth") else None
            shadow = None
            sh = css_rgba(s.get("shadow"))
            if sh:
                shadow = cc.TextShadow(color=sh[0], alpha=sh[1], diffuse=s.get("shadowBlur", 6) * 2, distance=4)
            bg = cc.TextBackground(color=s["bg"], alpha=s.get("bgOpacity", 1), round_radius=.2) if s.get("bg") else None
            seg = cc.TextSegment(txt, rng, style=style, border=border, shadow=shadow, background=bg,
                                 clip_settings=cc.ClipSettings(transform_x=(tr.get("x", .5) - .5) * 2,
                                                               transform_y=-(tr.get("y", .5) - .5) * 2,
                                                               rotation=tr.get("rotation", 0)))
            ad = min(c.get("animDur", .3), dur / US / 3)
            if c.get("anim", "none") != "none" and FADE_IN:
                seg.add_animation(FADE_IN, ad * US)
            if c.get("animOut", "none") != "none" and FADE_OUT:
                seg.add_animation(FADE_OUT, ad * US)
        sf.add_segment(seg, tname)
        stats[ttype.name] = stats.get(ttype.name, 0) + 1

out = sf.dumps().replace(os.path.abspath(MED).replace("\\", "/"), TOKEN + "/media")
open(os.path.join(DRAFT, "draft_content.json"), "w", encoding="utf-8").write(out)
meta = json.load(open(os.path.join(os.path.dirname(cc.__file__), "assets", "draft_meta_info.json")))
meta.update(draft_name=NAME, draft_fold_path=TOKEN, draft_root_path=TOKEN + "/..",
            tm_duration=sf.duration, draft_id=str(__import__("uuid").uuid5(__import__("uuid").NAMESPACE_URL, NAME)).upper())
open(os.path.join(DRAFT, "draft_meta_info.json"), "w", encoding="utf-8").write(json.dumps(meta, ensure_ascii=False))
print("segments", stats, "materials", len(mat_cache), "duration", sf.duration / US)
