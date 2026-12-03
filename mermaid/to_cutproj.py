#!/usr/bin/env python3
"""Turn a built v10 spec (work_<name>/spec.json) into an editable 9601 Cut project.

usage: python3 to_cutproj.py <spec.json> <project_dir>

- every shot -> its own media file (graded, no motion, 0.5 s handles) on the main track;
  push-in = scale keyframes, whip = blur transition
- headings, subtitles, lower thirds, cards, end card, logos -> text / shape / image clips
  (red words use *word* markup)
- animated pictograms, map, TELETEC frame, counters, alert bars, slates -> transparent WebM clips
- voice per sentence, music, every sound effect -> separate audio clips
"""
import json, math, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v9lib import S, GRADE, synth_sfx, write_wav, run

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC, PROJ = sys.argv[1], sys.argv[2]
spec = json.load(open(SPEC))
MED = os.path.join(PROJ, "media"); os.makedirs(MED, exist_ok=True)
TMP = os.path.join(S, "cutconv"); os.makedirs(TMP, exist_ok=True)
H = 0.5
W_, H_ = 1080, 1920
TOTAL = spec["total"]
r3 = lambda x: round(x, 3)
X = lambda px: r3(px / W_)
Y = lambda px: r3(px / H_)


def probe(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).decode().strip())


media, seen = [], {}
def add_media(name, typ):
    if name in seen: return seen[name]
    mid = f"m{len(media) + 1}"
    media.append(dict(id=mid, name=name, type=typ, duration=0)); seen[name] = mid
    return mid


# ---------------- main track: shots ----------------
def shot_job(i, s):
    if s["k"] == "blank":
        return None
    if s["k"] == "ref":
        src, pre = f"{S}/dl/ref_1127.mp4", "crop=1350:2400:405:900,scale=1080:1920:flags=lanczos"
        name = f"kaen_{s['in']:.2f}_{s['dur']:.2f}.mp4"
    else:
        src, pre = f"{S}/proxy/{s['src']}.mp4", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
        name = f"{s['src'].replace('C_', '').replace('K_', '')}_{s['in']:.2f}_{s['dur']:.2f}.mp4"
    sd = probe(src)
    a = max(0.0, s["in"] - H); b = min(sd, s["in"] + s["dur"] + H)
    out = os.path.join(MED, name)
    if not os.path.exists(out):
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", src, "-t", str(b - a), "-vf", f"fps=30,{pre},{GRADE},format=yuv420p",
             "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-movflags", "+faststart", out])
    return name, s["in"] - a


with ThreadPoolExecutor(4) as ex:
    jobs = list(ex.map(lambda p: shot_job(*p), enumerate(spec["shots"])))
black = os.path.join(MED, "black.mp4")
if not os.path.exists(black):
    run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x17181C:s=1080x1920:r=30:d=4", "-c:v", "libx264", "-pix_fmt", "yuv420p", black])

main, t = [], 0.0
for i, (s, j) in enumerate(zip(spec["shots"], jobs)):
    if j is None:
        mid, a = add_media("black.mp4", "video"), 0.5
    else:
        mid, a = add_media(j[0], "video"), j[1]
        md = probe(os.path.join(MED, j[0]))
        if a + s["dur"] > md - 0.02: a = max(0.0, md - 0.02 - s["dur"])
    D = s["dur"]
    c = dict(id=f"shot{i + 1:02d}", media=mid, start=r3(t), **{"in": r3(a)}, out=r3(a + D), volume=0, fit="cover")
    z0, z1 = s.get("z", (1.0, 1.06)) if s["k"] != "blank" else (1, 1)
    if z0 != z1:
        c["keys"] = {"transform.scale": [dict(t=0, v=z0), dict(t=r3(D), v=z1)]}
    else:
        c["transform"] = dict(x=.5, y=.5, scale=z0, rotation=0, opacity=1)
    prev = spec["shots"][i - 1] if i else None
    if s.get("wi") or (prev and prev.get("wo")):
        c["trans"] = dict(type="blur", dur=0.3)
    main.append(c); t += D

# ---------------- text measurement ----------------
def strip(w): return w.replace("<br>", "")

def words_text(ws):
    out, line = [], []
    for w in ws:
        if w["w"] == "<br>": out.append(" ".join(line)); line = []; continue
        line.append(f"*{w['w']}*" if w["red"] else w["w"])
    out.append(" ".join(line))
    return "\n".join(l for l in out if l)

ev = spec["events"]
need = []
def M(text, size, weight, ls=0):
    need.append(dict(text=text, size=size, weight=weight, ls=ls)); return len(need) - 1
for e in ev:
    if e["type"] == "head":
        e["_k"] = M(e["k"], 29, 400, 1.5)
        e["_h"] = M("\n".join(" ".join((f"*{w['w']}*" if w["red"] else w["w"]) for w in ln) for ln in e["lines"]), 98, 700)
        for c in e["chips"]: c["_m"] = M(c["w"], 36, 500)
    elif e["type"] == "lt":
        e["_n"] = M(e["n"], 46, 700); e["_r"] = M(e["r"], 29, 300)
json.dump(need, open(f"{TMP}/need.json", "w"), ensure_ascii=False)
run(["node", f"{HERE}/tools/measure.cjs", f"{TMP}/need.json", f"{TMP}/wid.json"])
WID = json.load(open(f"{TMP}/wid.json"))

# ---------------- overlay renders (alpha WebM) ----------------
TK = {"t0", "t1", "at", "ats", "alertAt", "c0", "c1", "swapAt", "at1", "at2", "drawAt", "fillAt", "pinAts"}
def shift(o, d, key=None):
    if isinstance(o, dict): return {k: shift(v, d, k) for k, v in o.items()}
    if isinstance(o, list): return [shift(v, d, key) for v in o]
    if key in TK and isinstance(o, (int, float)): return r3(o - d)
    return o

OVT = ("viz", "map", "teletec", "count", "alert", "slate")
ovs = [e for e in ev if e["type"] in OVT]
LABEL = dict(viz="ภาพ", map="แผนที่", teletec="กรอบTELETEC", count="ตัวเลข", alert="ป้ายเตือน", slate="บล็อกรอถ่าย")
def ov_job(k_e):
    k, e = k_e
    import hashlib; hsh = hashlib.md5(json.dumps(shift(e, e["t0"]), sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:6]
    name = f"g_{e['type']}{'_' + e['kind'] if e.get('kind') else ''}_{hsh}.webm"
    out = os.path.join(MED, name)
    if os.path.exists(out): return name
    d = r3(e["t1"] - e["t0"])
    sp = dict(total=d, events=[shift(e, e["t0"])])
    jf = f"{TMP}/ov{k}.json"; json.dump(sp, open(jf, "w"), ensure_ascii=False)
    run(["node", f"{HERE}/gfx/motion_v10.cjs", jf, f"{S}/logos", f"{TMP}/ov{k}.mov"])
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{TMP}/ov{k}.mov", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "30", "-b:v", "0",
         "-auto-alt-ref", "0", "-row-mt", "1", "-deadline", "good", "-cpu-used", "4", "-an", out])
    return name
with ThreadPoolExecutor(4) as ex:
    ov_names = list(ex.map(ov_job, enumerate(ovs)))

# ---------------- clip builders ----------------
groups = {g: [] for g in ("ov", "bg", "deco", "img", "txt")}
nid = [0]
def cid(p): nid[0] += 1; return f"{p}{nid[0]:03d}"

SH = "rgba(0,0,0,.55)"
def text(g, t0, t1, txt, size, weight, x, y, color="#ffffff", align="center", anim="fade", animOut="fade", box=.95, lh=1.25, ls=0, shadow=SH, prefix="txt", ad=.3):
    groups[g].append(dict(id=cid(prefix), start=r3(t0), duration=r3(t1 - t0), text=txt, anim=anim, animOut=animOut, animDur=ad,
        style=dict(font="Kanit", size=size, weight=weight, color=color, stroke="#000000", strokeWidth=0, bg="", bgOpacity=1,
                   shadow=shadow, shadowBlur=6 if shadow else 0, letterSpacing=ls, lineHeight=lh, boxWidth=box, align=align, accent="#FF2B2B"),
        transform=dict(x=x, y=y, scale=1, rotation=0, opacity=1)))
def shape(g, t0, t1, w, h, x, y, fill, typ="rect", radius=0, stroke="#ffffff", sw=0, op=1, anim="fade", animOut="fade", prefix="box", ad=.3):
    groups[g].append(dict(id=cid(prefix), kind="shape", start=r3(t0), duration=r3(t1 - t0), anim=anim, animOut=animOut, animDur=ad,
        shape=dict(type=typ, w=w, h=h, fill=fill, stroke=stroke, strokeWidth=sw, radius=radius),
        transform=dict(x=x, y=y, scale=1, rotation=0, opacity=op)))
def image(t0, t1, name, wpx, cx, cy, anim="fade", prefix="logo", g="img"):
    mid = add_media(name, "image")
    groups[g].append(dict(id=cid(prefix), media=mid, start=r3(t0), duration=r3(t1 - t0), fit="contain", anim=anim, animOut="fade",
        transform=dict(x=X(cx), y=Y(cy), scale=r3(wpx / W_), rotation=0, opacity=1)))

for f, src in (("lcs_logo.png", f"{HERE}/assets/lcs_logo.png"), ("lcs_logo_tag.png", f"{HERE}/assets/lcs_logo_tag.png"), ("isuzu_sanguanthai.png", f"{S}/logos/head-02.png")):
    if not os.path.exists(os.path.join(MED, f)): subprocess.run(["cp", src, os.path.join(MED, f)], check=True)

k = 0
for e in ev:
    ty, t0, t1 = e["type"], e["t0"], e["t1"]
    if ty in OVT:
        mid = add_media(ov_names[k], "video"); k += 1
        groups["ov"].append(dict(id=cid(e["type"]), media=mid, start=r3(t0), **{"in": 0}, out=r3(t1 - t0), volume=0, fit="cover"))
    elif ty == "logos":
        shape("deco", t0, t1, 210, 128, X(141), Y(246), "#ffffff", radius=12, anim="none", animOut="none", prefix="logocard")
        image(t0, t1, "lcs_logo.png", 178, 141, 246, anim="none")
        image(t0, t1, "isuzu_sanguanthai.png", 300, 896, 194 + 325 * 300 / 823 / 2, anim="none")
    elif ty == "head":
        top = e.get("y", 345); kw = WID[e["_k"]]
        shape("deco", t0, t1, 11, 11, X(61.5), Y(top + 20), "#FF2B2B", typ="ellipse", prefix="dot")
        text("txt", t0, t1, e["k"], 29, 400, X(79 + kw / 2), Y(top + 20), align="left", ls=1.5, anim="slideL", prefix="kicker")
        shape("deco", t0 + 0.05, t1, 170, 2, X(79 + kw + 12 + 85), Y(top + 20), "#ffffff", op=.75, anim="slideL", prefix="line")
        n = len(e["lines"]); hw = WID[e["_h"]]; lh = 98 * 1.08
        ats = [w["at"] for ln in e["lines"] for w in ln]
        htxt = "\n".join(" ".join((f"*{w['w']}*" if w["red"] else w["w"]) for w in ln) for ln in e["lines"])
        text("txt", min(ats), t1, htxt, 98, 700, X(56 + hw / 2), Y(top + 44 + n * lh / 2), align="left", lh=1.08, anim="slide", prefix="head")
        cy = top + 44 + n * lh + 20 + 31; cx = 56
        for c in e["chips"]:
            w = 22 + 10 + 10 + WID[c["_m"]] + 22
            shape("deco", c["at"], t1, w, 62, X(cx + w / 2), Y(cy), "rgba(15,17,22,.62)", radius=6, stroke="rgba(255,255,255,.35)", sw=1.5, anim="pop", prefix="chip")
            shape("deco", c["at"], t1, 10, 10, X(cx + 27), Y(cy), "#FF2B2B", typ="ellipse", anim="pop", prefix="chipdot")
            text("txt", c["at"], t1, c["w"], 36, 500, X(cx + 42 + WID[c["_m"]] / 2), Y(cy), align="left", anim="pop", shadow="", prefix="chiptxt")
            cx += w + 14
    elif ty == "sub":
        st = words_text(e["words"]); n = st.count("\n") + 1
        text("txt", min(w["at"] for w in e["words"] if w["w"] != "<br>"), t1, st, 52, 600, .5, Y(1300 + n * 52 * 1.3 / 2), lh=1.3, box=.926, prefix="sub", ad=.15)
    elif ty == "lt":
        nw, rw = WID[e["_n"]], WID[e["_r"]]
        shape("deco", t0, t1, nw + 52, 68, X(68 + (nw + 52) / 2), Y(1110 + 34), "#ffffff", anim="slideL", prefix="ltbox")
        shape("deco", t0, t1, 12, 68, X(62), Y(1110 + 34), "#E3202A", anim="slideL", prefix="ltbar")
        text("txt", t0, t1, e["n"], 46, 700, X(68 + 26 + nw / 2), Y(1110 + 34), color="#17181C", align="left", anim="slideL", shadow="", prefix="ltname")
        shape("deco", t0 + .1, t1, rw + 52, 48, X(56 + (rw + 52) / 2), Y(1184 + 24), "rgba(23,24,28,.9)", anim="slideL", prefix="ltbox")
        text("txt", t0 + .1, t1, e["r"], 29, 300, X(56 + 26 + rw / 2), Y(1184 + 24), align="left", anim="slideL", shadow="", prefix="ltrole")
    elif ty == "card":
        shape("bg", t0, t1, 1080, 1920, .5, .5, "#F3F4F6", anim="none", animOut="none", prefix="cardbg")
        if e.get("no"):
            shape("deco", t0 + .1, t1, 100, 100, .5, Y(740), "#E3202A", typ="ellipse", anim="pop", prefix="cardno")
            text("txt", t0 + .1, t1, e["no"], 60, 700, .5, Y(740), shadow="", anim="pop", prefix="cardno")
        n = len(e["lines"])
        ct = "\n".join(" ".join((f"*{w['w']}*" if w["red"] else w["w"]) for w in ln) for ln in e["lines"])
        text("txt", min(w["at"] for ln in e["lines"] for w in ln), t1, ct, 86, 700, .5, Y(830 + n * 86 * 1.15 / 2), color="#17181C", lh=1.15, shadow="", anim="slide", prefix="cardtxt")
        shape("deco", t0 + .5, t1, 400, 10, .5, Y(1115), "#E3202A", radius=5, anim="slideL", prefix="cardline")
    elif ty == "end":
        shape("bg", t0, t1, 1080, 1920, .5, .5, "#ffffff", anim="fade", animOut="none", prefix="endbg")
        image(t0 + .25, t1, "lcs_logo_tag.png", 500, 540, 520 + 745 * 500 / 1027 / 2, anim="zoom")
        text("txt", t0 + .45, t1, "×", 60, 400, .5, Y(967), color="#9aa0a6", shadow="", prefix="endx")
        text("txt", t0 + .45, t1, "เมอร์เมดโลจิสติกส์", 78, 700, .5, Y(1069), color="#17181C", shadow="", anim="slide", prefix="endname")
        image(t0 + .65, t1, "isuzu_sanguanthai.png", 540, 540, 1150 + 325 * 540 / 823 / 2, anim="zoom")

# ---------------- audio ----------------
aud = {"voice": [], "music": [], "sfx": []}
vfiles = {}
for f, ss, d, at, *g in spec["voice"]:
    if f not in vfiles:
        nm = "voice_kaen.m4a" if "ref_1127" in f else "voice_" + os.path.splitext(os.path.basename(f))[0].replace("v7_", "") + "_AI.m4a"
        out = os.path.join(MED, nm)
        if not os.path.exists(out):
            run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vn", "-af", "loudnorm=I=-17:TP=-2:LRA=9", "-ar", "48000", "-ac", "2", "-c:a", "aac", "-b:a", "160k", out])
        vfiles[f] = nm
    gdb = g[0] if g else 0
    aud["voice"].append(dict(id=cid("voice"), media=add_media(vfiles[f], "audio"), start=r3(at), **{"in": r3(ss)}, out=r3(ss + d),
                             volume=r3(10 ** (gdb / 20)), fadeIn=0.04, fadeOut=0.06))
mus = os.path.join(MED, "music_temp.m4a")
if True:
    run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(os.path.dirname(SPEC), "music.wav"), "-t", str(TOTAL), "-c:a", "aac", "-b:a", "160k", mus])
aud["music"].append(dict(id="music", media=add_media("music_temp.m4a", "audio"), start=0, **{"in": 0}, out=r3(TOTAL), volume=1, fadeOut=0.6))
SFXLEN = dict(whoosh=0.65, pop=0.35, hit=0.85, tick=0.25)
for kind in SFXLEN:
    out = os.path.join(MED, f"sfx_{kind}.wav")
    if not os.path.exists(out): write_wav(out, synth_sfx(1.2, [(kind, 0.2, 1.0)]))
for kind, at, *g in spec["sfx"]:
    st, a = at - 0.2, 0.0
    if st < 0: a, st = -st, 0.0
    aud["sfx"].append(dict(id=cid("sfx_" + kind), media=add_media(f"sfx_{kind}.wav", "audio"), start=r3(st), **{"in": r3(a)}, out=r3(SFXLEN[kind]),
                           volume=r3(g[0] if g else 1.0)))


# ---------------- tracks (no overlaps inside a track) ----------------
def lanes(clips, typ, name):
    def end(c): return c["start"] + (c["out"] - c["in"] if "out" in c else c["duration"])
    ls = []
    for c in sorted(clips, key=lambda c: c["start"]):
        for L in ls:
            if L[-1] <= c["start"] + 1e-3: L.append(end(c)); L.clips.append(c); break
        else:
            L = type("L", (list,), {})([end(c)]); L.clips = [c]; ls.append(L)
    return [dict(id=f"{name}{i + 1}", type=typ, name=f"{name} {i + 1}" if len(ls) > 1 else name, clips=L.clips) for i, L in enumerate(ls)]

tracks = [dict(id="main", type="video", name="ภาพหลัก", clips=main)]
tracks += lanes(groups["ov"], "video", "ภาพเคลื่อนไหว")
tracks += lanes(groups["bg"], "text", "พื้นการ์ด")
tracks += lanes(groups["deco"], "text", "กล่อง/จุด")
tracks += lanes(groups["img"], "video", "โลโก้")
tracks += lanes(groups["txt"], "text", "ข้อความ")
tracks += lanes(aud["voice"], "audio", "เสียงพูด")
tracks += lanes(aud["music"], "audio", "เพลงชั่วคราว")
tracks += lanes(aud["sfx"], "audio", "เสียงเอฟเฟกต์")

proj = dict(format="cutproj", version=1, name="เมอร์เมด × ISUZU LIFE CYCLE (9:16)", width=1080, height=1920, fps=30,
            background="#17181C", magnetic=True, media=media, tracks=tracks)
json.dump(proj, open(os.path.join(PROJ, "project.cutproj.json"), "w"), ensure_ascii=False, indent=1)
print("clips", sum(len(t["clips"]) for t in tracks), "tracks", len(tracks), "media", len(media))
