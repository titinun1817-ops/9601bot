#!/usr/bin/env python3
"""Mermaid × ISUZU LIFE CYCLE — 9:16 edit following storyboard v7.
usage: python3 build_v7.py <scratch> <out.mp4>
Sources: <scratch>/proxy (1080 portrait or 1920 landscape proxies), <scratch>/dl/ref_1127.mp4 (4K driver),
<scratch>/g7 (overlay PNGs from gfx/build_v7.cjs), <scratch>/vo (AI temp voice).
"""
import subprocess, sys, os, json

S, OUT = sys.argv[1], sys.argv[2]
P, G, VO, W = f"{S}/proxy", f"{S}/g7", f"{S}/vo", f"{S}/work7"
os.makedirs(W, exist_ok=True)
FPS = 30
GRADE = "eq=contrast=1.04:saturation=1.06"

def run(c):
    r = subprocess.run(c, capture_output=True, text=True)
    if r.returncode: print(" ".join(c)[:400]); print(r.stderr[-2500:]); sys.exit(1)

# owner AI voice segments (start, end) inside v7_owner.mp3 ; female inside v7_female.mp3
OWN = {1: (0.0, 2.3), 2: (3.9, 9.3), 3: (10.4, 14.1), 4: (15.2, 20.3), 5: (21.1, 25.3), 6: (26.2, 32.2),
       7: (33.1, 43.5), 8: (43.6, 53.5), 9: (53.6, 60.4), 10: (60.5, 68.5), 11: (69.0, 71.4), 12: (72.1, 75.76)}
FEM = {1: (0.0, 10.5), 2: (12.3, 17.92)}

# ---------------------------------------------------------------- shots
# kind: v=video proxy, ref=4K driver crop, img=png still (card/sketch), each: (kind, src, in, dur, extra)
# landscape proxies are cropped to the centre (or x-offset 0..1) for 9:16
SH = []
def v(src, ss, dur, x=0.5, zoom=1.0): SH.append(("v", src, ss, dur, {"x": x, "zoom": zoom}))
def ref(ss, dur): SH.append(("ref", "", ss, dur, {}))
def img(src, dur): SH.append(("img", src, 0, dur, {}))

EDL = json.load(open(os.path.join(os.path.dirname(__file__), "edl_v7.json")))
for s in EDL["shots"]:
    k = s["k"]
    if k == "v": v(s["src"], s["in"], s["dur"], s.get("x", 0.5), s.get("zoom", 1.0))
    elif k == "ref": ref(s["in"], s["dur"])
    else: img(s["src"], s["dur"])

def build_shot(i, kind, src, ss, dur, ex):
    o = f"{W}/s{i:03d}.mp4"
    if kind == "img":
        vf = f"scale=1080:1920,zoompan=z='1+0.0006*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={int(round(dur*FPS))}:s=1080x1920:fps={FPS},format=yuv420p"
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", f"{G}/{src}.png", "-t", str(dur), "-vf", vf]
    elif kind == "ref":
        vf = f"crop=1350:2400:405:900,scale=1080:1920,fps={FPS},{GRADE},format=yuv420p"
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", f"{S}/dl/ref_1127.mp4", "-t", str(dur), "-vf", vf]
    else:
        z, x = ex["zoom"], ex["x"]
        # portrait: scale to 1080x1920 (*zoom) and centre crop; landscape: scale height 1920 then crop x by offset
        vf = (f"scale=w='if(gt(iw,ih),-2,1080*{z})':h='if(gt(iw,ih),1920*{z},-2)',"
              f"crop=1080:1920:'(iw-1080)*{x}':'(ih-1920)/2',fps={FPS},{GRADE},format=yuv420p")
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", f"{P}/{src}.mp4", "-t", str(dur), "-vf", vf]
    run(cmd + ["-an", "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", o])
    return o

parts, t, starts = [], 0.0, []
for i, (kind, src, ss, dur, ex) in enumerate(SH):
    starts.append(t); parts.append(build_shot(i, kind, src, ss, dur, ex)); t += dur
TOTAL = t
open(f"{W}/list.txt", "w").write("".join(f"file '{p}'\n" for p in parts))
base = f"{W}/base.mp4"
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{W}/list.txt", "-c", "copy", base])

# ---------------------------------------------------------------- overlays
ov = EDL["overlays"]   # [png, start, end]
ins, fc, last = ["-i", base], "", "[0:v]"
for i, (png, a, b) in enumerate(ov):
    ins += ["-loop", "1", "-t", f"{TOTAL}", "-i", f"{G}/{png}.png"]
    fd = 0.15
    fc += (f"[{i+1}:v]format=rgba,trim=0:{b+0.1},fade=t=in:st={a}:d={fd}:alpha=1,fade=t=out:st={max(a, b-fd)}:d={fd}:alpha=1[o{i}];"
           f"{last}[o{i}]overlay=enable='between(t,{a},{b})':shortest=0[v{i}];")
    last = f"[v{i}]"
fc += f"{last}fade=t=in:st=0:d=0.4,fade=t=out:st={TOTAL-0.8}:d=0.8[vout]"
open(f"{W}/fc.txt", "w").write(fc)
vid = f"{W}/video.mp4"
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex_script", f"{W}/fc.txt", "-map", "[vout]", "-t", f"{TOTAL}",
     "-c:v", "libx264", "-preset", "fast", "-crf", "19", "-pix_fmt", "yuv420p", vid])

# ---------------------------------------------------------------- audio
# voice placements: ["own"|"fem"|"ref", seg/ss, at, (dur for ref)]
music = f"{W}/music.wav"
chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (130.81, 196.0, 261.63), (196.0, 246.94, 293.66)]
expr = "+".join(f"between(mod(t,16),{k*4},{k*4+4})*(sin(2*PI*{a}*t)+0.7*sin(2*PI*{b}*t)+0.6*sin(2*PI*{c}*t)+0.5*sin(2*PI*{a/2}*t))"
                for k, (a, b, c) in enumerate(chords))
stop = EDL.get("music_stop", [0, 0])
run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='0.07*(0.65+0.35*sin(2*PI*t*1.25)^2)*({expr})':s=48000:d={TOTAL}",
     "-af", f"lowpass=f=1600,aecho=0.8:0.6:150|300:0.25|0.12,volume='if(between(t,{stop[0]},{stop[1]}),0,1)':eval=frame,afade=t=in:d=1.5,afade=t=out:st={TOTAL-3}:d=3", music])
ains, fcs, labels = [], "", []
for j, (kind, seg, at, *rest) in enumerate(EDL["voice"]):
    if kind == "own": a, b = OWN[seg]; ains += ["-ss", str(a), "-t", str(b - a), "-i", f"{VO}/v7_owner.mp3"]
    elif kind == "fem": a, b = FEM[seg]; ains += ["-ss", str(a), "-t", str(b - a), "-i", f"{VO}/v7_female.mp3"]
    else: ains += ["-ss", str(seg), "-t", str(rest[0]), "-i", f"{S}/dl/ref_1127.mp4"]
    d = int(at * 1000)
    fcs += f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.05,adelay={d}|{d}[a{j}];"
    labels.append(f"[a{j}]")
nv = len(labels)
for j, (src, ss, at, dur, vol) in enumerate(EDL.get("nat", [])):
    ains += ["-ss", str(ss), "-t", str(dur), "-i", f"{P}/{src}.mp4"]
    d = int(at * 1000)
    fcs += f"[{nv+j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},afade=t=in:d=0.3,afade=t=out:st={dur-0.4}:d=0.4,adelay={d}|{d}[n{j}];"
ains += ["-i", music]
mi = nv + len(EDL.get("nat", []))
duck = "+".join(f"between(t,{at-0.2},{at+dur+0.3})" for at, dur in EDL["voice_spans"])
fcs += (f"{''.join(labels)}amix=inputs={nv}:normalize=0,loudnorm=I=-17:TP=-2:LRA=9[voice];"
        f"[{mi}:a]volume='if({duck},0.22,0.75)':eval=frame[mus];")
nat = "".join(f"[n{j}]" for j in range(len(EDL.get("nat", []))))
fcs += f"[voice][mus]{nat}amix=inputs={2+len(EDL.get('nat', []))}:normalize=0,alimiter=limit=0.89,atrim=0:{TOTAL}[aout]"
open(f"{W}/afc.txt", "w").write(fcs)
aud = f"{W}/audio.wav"
run(["ffmpeg", "-v", "error", "-y", *ains, "-filter_complex_script", f"{W}/afc.txt", "-map", "[aout]", "-ar", "48000", "-ac", "2", aud])
run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", aud, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
     "-movflags", "+faststart", OUT])
print("done", OUT, f"{TOTAL:.2f}s")
