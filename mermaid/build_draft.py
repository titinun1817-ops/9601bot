#!/usr/bin/env python3
"""Mermaid Logistics x ISUZU LIFE CYCLE SOLUTIONS - 9:16 draft (2:00).
Builds draft MP4 from proxies (1080x1920/30fps), overlay PNGs and AI voice.
usage: python3 build_draft.py <scratch_dir> <out.mp4>
"""
import subprocess, sys, os

S = sys.argv[1]
OUT = sys.argv[2]
P, G, VO = f"{S}/proxy", f"{S}/gfx", f"{S}/vo"
W = f"{S}/work"; os.makedirs(W, exist_ok=True)
REF = f"{S}/dl/ref_1127.mp4"
FPS = 30
GRADE = "eq=contrast=1.05:saturation=1.08:gamma=0.98"

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-3000:]); sys.exit(1)

def clip(name, src, ss, dur, still=False):
    o = f"{W}/{name}.mp4"
    if still:
        vf = (f"scale=1188:2112,zoompan=z='1+0.0008*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':"
              f"d={int(dur*FPS)}:s=1080x1920:fps={FPS},format=yuv420p")
        cmd = ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", src, "-t", str(dur), "-vf", vf]
    else:
        vf = f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps={FPS},{GRADE},format=yuv420p"
        cmd = ["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", src, "-t", str(dur), "-vf", vf]
    run(cmd + ["-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", o])
    return o

# ---------------- timeline (video shots, in order) ----------------
shots = [
    # SEG1 hook 0-6
    ("IMG_7870", 1.0, 3.0), ("IMG_7873", 5.0, 3.0),
    # SEG2 title 6-13
    ("IMG_7892", 3.0, 7.0),
    # SEG3 owner A 13-24.4
    ("AI:ai_owner", 0, 4.5), ("IMG_7891", 5.0, 3.4), ("IMG_7894", 4.0, 3.5),
    # SEG4 wheel + training 24.4-35.1
    ("GFX:wheel", 0, 8.1), ("IMG_7943", 10.0, 2.6),
    # SEG5 male driver testimonial 35.1-71.6 (ref with cutaways)
    ("REF", 0, 36.5),
    # SEG6 female driver 71.6-84.6
    ("AI:ai_female", 0, 4.0), ("IMG_7941", 2.0, 4.0), ("IMG_7938", 0.0, 3.0), ("IMG_7869", 1.0, 2.0),
    # SEG7 montage 84.6-103.6 + owner C 103.6-110
    ("IMG_7875", 0.5, 3.0), ("IMG_7876", 3.0, 3.0), ("IMG_7882", 0.5, 3.0), ("IMG_7885", 0.5, 3.0),
    ("IMG_7899", 4.0, 3.0), ("IMG_7948", 2.0, 4.0), ("IMG_7951", 0.0, 6.4),
    # SEG8 end card 110-120
    ("END", 0, 10.0),
]

def wheel_clip(dur):
    # wheel0..4 stepping on owner B words (relative times)
    steps = [(0, 0.8), (1, 1.8), (2, 1.0), (3, 3.0), (4, 1.5)]
    parts = []
    for i, (n, d) in enumerate(steps):
        parts.append(clip(f"wheel_{n}", f"{G}/wheel{n}.png", 0, d, still=True))
    lst = f"{W}/wheel.txt"
    open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
    o = f"{W}/wheel.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", o])
    return o

def ref_clip():
    # male driver test cut with B-roll cutaways (video only)
    base = f"{W}/ref_base.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", REF, "-t", "36.5", "-vf",
         f"scale=1080:1920,fps={FPS},{GRADE},format=yuv420p", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", base])
    cuts = [("IMG_7887", 2.0, 1.5, 3.9), ("IMG_7886", 1.0, 3.9, 6.7), ("IMG_7888", 0.0, 12.0, 16.0),
            ("IMG_7897", 5.0, 16.7, 21.0), ("IMG_7891", 10.0, 25.0, 30.0)]
    ins, fc, last = ["-i", base], "", "[0:v]"
    for i, (src, ss, a, b) in enumerate(cuts):
        ins += ["-ss", str(ss), "-itsoffset", str(a), "-i", f"{P}/{src}.mp4"]
        fc += (f"[{i+1}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,{GRADE},"
               f"setpts=PTS-STARTPTS+{a}/TB[c{i}];{last}[c{i}]overlay=enable='between(t,{a},{b})':eof_action=pass[v{i}];")
        last = f"[v{i}]"
    o = f"{W}/ref.mp4"
    run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc.rstrip(";"), "-map", last,
         "-t", "36.5", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", o])
    return o

parts = []
for i, (src, ss, dur) in enumerate(shots):
    if src.startswith("AI:"):
        parts.append(clip(f"s{i:02d}", f"{G}/{src[3:]}.png", 0, dur, still=True))
    elif src == "GFX:wheel":
        parts.append(wheel_clip(dur))
    elif src == "REF":
        parts.append(ref_clip())
    elif src == "END":
        parts.append(clip(f"s{i:02d}", f"{G}/end.png", 0, dur, still=True))
    else:
        parts.append(clip(f"s{i:02d}", f"{P}/{src}.mp4", ss, dur))
lst = f"{W}/all.txt"
open(lst, "w").write("".join(f"file '{p}'\n" for p in parts))
base = f"{W}/base.mp4"
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", base])

# ---------------- overlays (png, start, end) ----------------
R = 35.1   # ref start
F = 71.6   # female section start
ov = [
    ("hook", 0.3, 5.8), ("title", 6.6, 12.8),
    ("name_owner", 13.4, 17.4), ("tag_ai", 13.0, 17.5),
    ("sub_o1", 13.1, 15.6), ("sub_o2", 15.7, 18.6), ("sub_o3", 18.7, 24.3),
    ("sub_o4", 24.5, 28.3), ("sub_o5", 28.4, 32.4), ("sub_o6", 32.5, 35.0),
    ("name_driver", R + 6.8, R + 11.5),
    ("sub_d1", R + 0.0, R + 2.7), ("sub_d2", R + 2.7, R + 3.9), ("sub_d3", R + 3.9, R + 8.7),
    ("sub_d4", R + 8.7, R + 12.0), ("sub_d5", R + 12.0, R + 16.0), ("sub_d6", R + 16.0, R + 21.0),
    ("sub_d7", R + 21.0, R + 25.0), ("sub_d8", R + 25.0, R + 30.0), ("sub_d9", R + 30.0, R + 36.4),
    ("name_female", F + 0.3, F + 4.0), ("tag_ai", F, F + 11.5),
    ("sub_f1", F + 0.4, F + 2.4), ("sub_f2", F + 2.4, F + 5.9), ("sub_f3", F + 5.9, F + 8.4), ("sub_f4", F + 8.4, F + 11.5),
    ("tag_ai", 103.6, 110.0), ("sub_o7", 104.0, 106.6), ("sub_o8", 106.6, 110.0),
]
ins, fc, last = ["-i", base], "", "[0:v]"
for i, (png, a, b) in enumerate(ov):
    ins += ["-loop", "1", "-t", "120", "-i", f"{G}/{png}.png"]
    fc += (f"[{i+1}:v]format=rgba,fade=t=in:st={a}:d=0.2:alpha=1,fade=t=out:st={b-0.2}:d=0.2:alpha=1[o{i}];"
           f"{last}[o{i}]overlay=enable='between(t,{a},{b})'[v{i}];")
    last = f"[v{i}]"
fc += f"{last}fade=t=in:st=0:d=0.3,fade=t=out:st=119.3:d=0.7[vout]"
vid = f"{W}/video.mp4"
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[vout]", "-t", "120",
     "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", vid])

# ---------------- audio ----------------
# temp music bed: soft synth pad (A minor-ish progression), replace with licensed track later
music = f"{W}/music.wav"
chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (164.81, 207.65, 246.94)]
expr = []
for k, (a, b, c) in enumerate(chords):
    gate = f"between(mod(t,16),{k*4},{k*4+4})"
    expr.append(f"{gate}*(sin(2*PI*{a}*t)+0.8*sin(2*PI*{b}*t)+0.7*sin(2*PI*{c}*t)+0.5*sin(2*PI*{a/2}*t))")
pulse = "(0.6+0.4*sin(2*PI*t*1.5)^2)"
run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
     f"aevalsrc='0.08*{pulse}*({'+'.join(expr)})':s=48000:d=120",
     "-af", "lowpass=f=1800,aecho=0.8:0.7:120|240:0.25|0.15,afade=t=in:d=2,afade=t=out:st=116:d=4", music])

def a_in(path, ss=0, dur=None):
    a = ["-ss", str(ss)] + (["-t", str(dur)] if dur else []) + ["-i", path]
    return a

ains = []
ains += a_in(f"{P}/IMG_7870.mp4", 1.0, 3.0)          # 0 nat sound hook
ains += a_in(f"{P}/IMG_7873.mp4", 5.0, 3.0)          # 1
ains += a_in(f"{VO}/owner.mp3", 0, 11.4)             # 2 owner A
ains += a_in(f"{VO}/owner.mp3", 11.4, 10.7)          # 3 owner B
ains += a_in(REF, 0, 36.5)                           # 4 male driver real
ains += a_in(f"{VO}/driver_f.mp3")                   # 5 female AI
ains += a_in(f"{VO}/owner.mp3", 22.1)                # 6 owner C
ains += a_in(music)                                  # 7
ains += a_in(f"{P}/IMG_7899.mp4", 4.0, 3.0)          # 8 nat loading
def d(sec): return int(sec * 1000)
afc = (
    f"[0:a]volume=0.5,adelay={d(0)}|{d(0)}[n0];[1:a]volume=0.5,adelay={d(3)}|{d(3)}[n1];"
    f"[8:a]volume=0.35,adelay={d(96.6)}|{d(96.6)}[n2];"
    f"[2:a]adelay={d(13.0)}|{d(13.0)}[v1];[3:a]adelay={d(24.4)}|{d(24.4)}[v2];"
    f"[4:a]afade=t=in:d=0.15,afade=t=out:st=36.2:d=0.3,adelay={d(35.1)}|{d(35.1)}[v3];"
    f"[5:a]adelay={d(72.0)}|{d(72.0)}[v4];[6:a]adelay={d(104.0)}|{d(104.0)}[v5];"
    f"[v1][v2][v3][v4][v5]amix=inputs=5:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[voice];"
    # music: duck under voice sections, up in hook/title/montage/end
    f"[7:a]volume='if(between(t,13,35.1)+between(t,35.1,71.6)+between(t,71.6,84.6)+between(t,103.6,110),0.18,0.6)':eval=frame[mus];"
    f"[voice][mus][n0][n1][n2]amix=inputs=5:normalize=0,alimiter=limit=0.89,atrim=0:120[aout]"
)
aud = f"{W}/audio.wav"
run(["ffmpeg", "-v", "error", "-y", *ains, "-filter_complex", afc, "-map", "[aout]", "-ar", "48000", "-ac", "2", aud])
run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", aud, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
     "-shortest", "-movflags", "+faststart", OUT])
print("done", OUT)
