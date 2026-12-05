#!/usr/bin/env python3
"""v9 engine: spec (shots + overlay events + voice + sfx) -> 9:16 MP4.
Spec builders: kaen_v9.py (พี่แก่น ใหม่), main_v9.py (คลิปหลัก 2:00).
Shot kinds: v (portrait proxy 1080x1920 in <S>/proxy), ref (4K พี่แก่น crop), blank (overlay slate/card covers it).
Motion: slow push z0->z1, whip-in/out (scale boost + side shift + horizontal blur) on cuts marked whip.
"""
import json, os, subprocess, sys, wave
import numpy as np

S = os.environ.get("S", "/tmp/claude-0/-workspace-9601bot/c53814e7-b0cd-5fc1-99fb-71138af7eea5/scratchpad")
HERE = os.path.dirname(os.path.abspath(__file__))
FPS, SR = 30, 48000
GRADE = "eq=contrast=1.06:saturation=1.12:gamma=0.98,vignette=angle=0.45"


def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode:
        print(" ".join(map(str, c))[:600]); print(r.stderr[-3000:]); sys.exit(1)
    return r


# ------------------------------------------------------------------ helpers for spec authors
def words(text, t0, t1):
    """'อีซูซุ *ตอบโจทย์* กับผม' spread word reveal times over [t0,t1]. *x* = red."""
    ws = text.split()
    n = max(1, len(ws))
    out = []
    for i, w in enumerate(ws):
        red = w.startswith("*") and w.endswith("*")
        out.append(dict(w=w.strip("*").replace("_", " "), at=round(t0 + (t1 - t0) * i / n, 3), red=red))
    return out


def sub(text, t0, t1, speak_end=None):
    """subtitle event: words appear across speech span, line break with '/'."""
    se = speak_end or t1
    text = text.replace("/", " <br> ")
    ws = words(text, t0, t0 + (se - t0) * 0.85)
    for w in ws:
        if w["w"] == "<br>": w["w"] = "<br>"
    return dict(type="sub", t0=t0, t1=t1, words=ws)


def head(k, lines, t0, t1, ats=None, chips=None, y=None):
    """lines: list of strings (words space separated, *red*). ats: per-word reveal times (flattened) or None -> stagger."""
    L, i = [], 0
    for ln in lines:
        row = []
        for w in ln.split():
            red = w.startswith("*") and w.endswith("*")
            at = ats[i] if ats and i < len(ats) else t0 + 0.12 + 0.16 * i
            row.append(dict(w=w.strip("*").replace("_", " "), at=round(at, 3), red=red)); i += 1
        L.append(row)
    e = dict(type="head", k=k, lines=L, t0=t0, t1=t1, chips=chips or [])
    if y: e["y"] = y
    return e


# ------------------------------------------------------------------ video
def build_shot(i, s, W):
    o = f"{W}/s{i:03d}.mp4"
    D = s["dur"]
    z0, z1 = s.get("z", (1.0, 1.06))
    wi, wo = s.get("wi", 0), s.get("wo", 0)  # direction -1/1, 0 none
    WT = 0.14
    win = f"max(0,1-t/{WT})" if wi else "0"
    wout = f"max(0,(t-{D - WT})/{WT})" if wo else "0"
    Z = f"({z0}+({z1}-{z0})*t/{D}+0.14*({win}+{wout}))"
    SH = f"((in_w-1080)/2)*(({-wi})*{win}+({wo})*{wout})"
    blur_en = []
    if wi: blur_en.append(f"lt(t,{WT})")
    if wo: blur_en.append(f"gt(t,{D - WT})")
    mot = (f"scale=w='2*trunc(540*{Z})':h=-2:eval=frame:flags=bicubic,"
           f"crop=1080:1920:x='(in_w-1080)/2+{SH}':y='(in_h-1920)/2'")
    if blur_en: mot += f",avgblur=sizeX=56:sizeY=1:enable='{'+'.join(blur_en)}'"
    k = s["k"]
    if k == "blank":
        cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=0x17181C:s=1080x1920:r={FPS}:d={D}", "-vf", "format=yuv420p"]
    else:
        if k == "ref":
            pre = "crop=1350:2400:405:900,scale=1080:1920:flags=lanczos"
            src = f"{S}/dl/ref_1127.mp4"
        else:
            pre = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
            src = f"{S}/proxy/{s['src']}.mp4"
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(s["in"]), "-i", src, "-t", str(D),
               "-vf", f"fps={FPS},{pre},{mot},{GRADE},format=yuv420p"]
    run(cmd + ["-an", "-r", str(FPS), "-frames:v", str(round(D * FPS)), "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", o])
    return o


# ------------------------------------------------------------------ audio synthesis (temp music + sfx)
def env_exp(n, tau):
    return np.exp(-np.arange(n) / (tau * SR))


def synth_music(total, bpm=100, stops=(), seed=3):
    rng = np.random.default_rng(seed)
    n = int(total * SR) + SR
    L = np.zeros(n); R = np.zeros(n)
    beat = 60 / bpm
    prog = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]  # Am F C G (midi)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    nb = int(total / beat) + 2
    t_all = np.arange(n) / SR
    # pad
    for b in range(0, nb, 4):
        ch = prog[(b // 4) % 4]; st = int(b * beat * SR); ln = int(4 * beat * SR)
        if st >= n: break
        ln = min(ln, n - st); tt = np.arange(ln) / SR
        a = np.minimum(1, tt / 0.4) * np.minimum(1, (ln / SR - tt) / 0.4)
        sig = sum(np.sin(2 * np.pi * hz(m - 12) * tt + k) * 0.5 + np.sin(2 * np.pi * hz(m) * 1.003 * tt) * 0.25 for k, m in enumerate(ch))
        L[st:st + ln] += 0.05 * a * sig; R[st:st + ln] += 0.05 * a * sig
    def hit(pos, sig, pan=0.0):
        st = int(pos * SR)
        if st >= n: return
        e = min(len(sig), n - st)
        L[st:st + e] += sig[:e] * (1 - pan); R[st:st + e] += sig[:e] * (1 + pan)
    for b in range(nb):
        t = b * beat
        bar = b // 4; ch = prog[bar % 4]
        intro = t < 4 * beat * 2
        # kick every beat (soft four-on-floor), skip intro
        if not intro:
            m = int(0.35 * SR); tt = np.arange(m) / SR
            f = 50 + 70 * np.exp(-tt / 0.03)
            hit(t, 0.55 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(m, 0.11))
            if b % 2 == 1:  # clap on 2 & 4
                m = int(0.2 * SR); nz = rng.standard_normal(m)
                nz = np.convolve(nz, np.ones(6) / 6, "same") - np.convolve(nz, np.ones(40) / 40, "same")
                hit(t, 0.22 * nz * env_exp(m, 0.05))
            # bass 8ths
            for h in (0, 0.5):
                m = int(0.28 * beat * 2 * SR); tt = np.arange(m) / SR
                fr = hz(ch[0] - 24)
                sg = (np.sin(2 * np.pi * fr * tt) + 0.3 * np.sin(4 * np.pi * fr * tt)) * env_exp(m, 0.12)
                hit(t + h * beat, 0.32 * sg)
        # hats 8ths offbeat
        if not intro or b % 2:
            m = int(0.06 * SR); nz = rng.standard_normal(m); nz = nz - np.convolve(nz, np.ones(4) / 4, "same")
            hit(t + 0.5 * beat, 0.07 * nz * env_exp(m, 0.015), pan=0.3)
        # pluck arpeggio 16ths
        arp = [ch[0], ch[1], ch[2], ch[1] + 12]
        for s16 in range(4):
            m = int(0.25 * SR); tt = np.arange(m) / SR
            fr = hz(arp[(b * 4 + s16) % 4] + 12)
            sg = (np.sin(2 * np.pi * fr * tt) + 0.4 * np.sin(4 * np.pi * fr * tt) + 0.15 * np.sin(6 * np.pi * fr * tt)) * env_exp(m, 0.07)
            hit(t + s16 * beat / 4, 0.06 * sg, pan=0.35 if s16 % 2 else -0.35)
    mix = np.stack([L, R], 1)[: int(total * SR)]
    fade = np.ones(len(mix))
    fo = int(2.5 * SR); fade[-fo:] = np.linspace(1, 0, fo)
    fi = int(0.6 * SR); fade[:fi] = np.linspace(0, 1, fi)
    for a, b in stops:
        ia, ib = int(a * SR), int(b * SR)
        fade[ia:ib] = 0.0
        r = int(0.25 * SR); fade[ib:ib + r] *= np.linspace(0, 1, min(r, len(fade) - ib))
    return mix * fade[:, None]


def synth_sfx(total, events, seed=5):
    rng = np.random.default_rng(seed)
    n = int(total * SR)
    out = np.zeros((n, 2))
    for kind, at, *g in events:
        gain = g[0] if g else 1.0
        if kind == "whoosh":
            m = int(0.42 * SR); tt = np.arange(m) / SR
            nz = rng.standard_normal(m)
            # sweep band: crude moving lowpass via cumulative smoothing amount
            out_s = np.zeros(m); y = 0.0
            for i in range(m):
                a = 0.02 + 0.5 * (i / m)
                y += a * (nz[i] - y); out_s[i] = y
            e = np.sin(np.pi * np.minimum(1, tt / 0.42)) ** 2
            sg = 0.35 * out_s * e; st = int((at - 0.2) * SR)
            pan = np.linspace(-0.6, 0.6, m)
            stereo = np.stack([sg * (1 - pan), sg * (1 + pan)], 1)
        elif kind == "pop":
            m = int(0.12 * SR); tt = np.arange(m) / SR
            sg = 0.25 * np.sin(2 * np.pi * (900 - 2500 * tt) * tt) * env_exp(m, 0.03)
            st = int(at * SR); stereo = np.stack([sg, sg], 1)
        elif kind == "hit":
            m = int(0.6 * SR); tt = np.arange(m) / SR
            f = 45 + 90 * np.exp(-tt / 0.04)
            sg = 0.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) * env_exp(m, 0.18)
            nz = rng.standard_normal(m) * env_exp(m, 0.03) * 0.15
            sg = sg + nz; st = int(at * SR); stereo = np.stack([sg, sg], 1)
        elif kind == "tick":
            m = int(0.03 * SR); sg = 0.12 * rng.standard_normal(m) * env_exp(m, 0.005)
            st = int(at * SR); stereo = np.stack([sg, sg], 1)
        else:
            continue
        st = max(0, st); e = min(len(stereo), n - st)
        if e > 0: out[st:st + e] += stereo[:e] * gain
    return out


def write_wav(p, x):
    x = np.clip(x, -1, 1)
    with wave.open(p, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())


# ------------------------------------------------------------------ build
def build(spec, out, name):
    W = f"{S}/work_{name}"; os.makedirs(W, exist_ok=True)
    shots = spec["shots"]
    total = round(sum(s["dur"] for s in shots), 3)
    spec["total"] = total
    json.dump(spec, open(f"{W}/spec.json", "w"), ensure_ascii=False, indent=1)
    only_audio = os.environ.get("ONLY_AUDIO")
    # overlay (node) in background while shots render
    ovp = None
    if not only_audio and not os.environ.get("SKIP_OV"):
        ovp = subprocess.Popen(["node", f"{HERE}/gfx/" + spec.get("renderer", "motion_v9.cjs"), f"{W}/spec.json", f"{S}/logos", f"{W}/ov.mov"],
                               stdout=open(f"{W}/ov.log", "w"), stderr=subprocess.STDOUT)
    if not only_audio:
        parts = [build_shot(i, s, W) for i, s in enumerate(shots)]
        open(f"{W}/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
        run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W}/list.txt", "-c", "copy", f"{W}/base.mp4"])
        print("base done", flush=True)
    if ovp:
        ovp.wait()
        if ovp.returncode: print(open(f"{W}/ov.log").read()[-2000:]); sys.exit(1)
    # ---- audio
    # voice: [file, ss, dur, at, gain_db]
    ains, fc, lab = [], "", []
    for j, (f, ss, dur, at, *g) in enumerate(spec["voice"]):
        gdb = g[0] if g else 0
        ains += ["-ss", str(ss), "-t", str(dur), "-i", f]
        d = int(at * 1000)
        fc += f"[{j}:a]aresample={SR},aformat=channel_layouts=stereo,volume={gdb}dB,afade=t=in:d=0.04,afade=t=out:st={max(0, dur - 0.06)}:d=0.06,adelay={d}|{d}[a{j}];"
        lab.append(f"[a{j}]")
    fc += f"{''.join(lab)}amix=inputs={len(lab)}:normalize=0,apad=whole_dur={total},loudnorm=I=-17:TP=-2:LRA=9,aresample={SR}[voice]"
    open(f"{W}/vfc.txt", "w").write(fc)
    run(["ffmpeg", "-v", "error", "-y", *ains, "-filter_complex_script", f"{W}/vfc.txt", "-map", "[voice]", "-ar", str(SR), "-ac", "2", "-t", str(total), f"{W}/voice.wav"])
    mus = synth_music(total, bpm=spec.get("bpm", 100), stops=spec.get("music_stops", []))
    # duck under voice spans
    g = np.full(len(mus), spec.get("music_gain", 0.9))
    for at, dur in spec["voice_spans"]:
        a, b = int((at - 0.25) * SR), int((at + dur + 0.35) * SR)
        g[max(0, a):b] = spec.get("duck_gain", 0.32)
    k = int(0.15 * SR); g = np.convolve(g, np.ones(k) / k, "same")
    write_wav(f"{W}/music.wav", mus * g[:, None])
    write_wav(f"{W}/sfx.wav", synth_sfx(total, spec.get("sfx", [])))
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{W}/voice.wav", "-i", f"{W}/music.wav", "-i", f"{W}/sfx.wav", "-filter_complex",
         f"[0:a][1:a][2:a]amix=inputs=3:normalize=0,alimiter=limit=0.89:level=false,atrim=0:{total}[a]", "-map", "[a]", "-ar", str(SR), f"{W}/audio.wav"])
    if only_audio:
        run(["ffmpeg", "-v", "error", "-y", "-i", out, "-i", f"{W}/audio.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", f"{out}.tmp.mp4"])
        os.replace(f"{out}.tmp.mp4", out); print("audio replaced"); return
    # ---- composite
    run(["ffmpeg", "-v", "error", "-y", "-i", f"{W}/base.mp4", "-i", f"{W}/ov.mov", "-i", f"{W}/audio.wav", "-filter_complex",
         f"[0:v]scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int,format=gbrp[b];[1:v]format=gbrap[o];[b][o]overlay=0:0:format=gbrp,fade=t=in:st=0:d=0.3,fade=t=out:st={total - 0.6}:d=0.6,"
         f"scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p[v]",
         "-map", "[v]", "-map", "2:a", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-x264-params", "aq-mode=3",
         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k",
         "-t", str(total), "-movflags", "+faststart", out])
    print("done", out, total)
