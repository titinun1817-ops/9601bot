#!/usr/bin/env python3
"""Footage QC: per clip duration, sharpness, shake, exposure + 4-frame strip.
usage: python3 qc_footage.py <proxy_dir> <out_dir> [glob]
writes <out_dir>/qc.tsv and <out_dir>/strips/<name>.jpg
"""
import cv2, glob, os, sys, numpy as np

src, out = sys.argv[1], sys.argv[2]
pat = sys.argv[3] if len(sys.argv) > 3 else "*.mp4"
os.makedirs(f"{out}/strips", exist_ok=True)
rows = []
done = set()
if os.path.exists(f"{out}/qc.tsv"):
    for l in open(f"{out}/qc.tsv").read().splitlines()[1:]:
        done.add(l.split("\t")[0]); rows.append(l)

for f in sorted(glob.glob(f"{src}/{pat}")):
    name = os.path.basename(f)[:-4]
    if name in done:
        continue
    cap = cv2.VideoCapture(f)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    if n < 10:
        continue
    W, H = int(cap.get(3)), int(cap.get(4))
    sharp, shake, lum, clip_hi, clip_lo = [], [], [], [], []
    prev = None
    step = max(1, int(fps / 6))  # ~6 samples/sec
    i = 0
    while True:
        ok = cap.grab()
        if not ok:
            break
        if i % step == 0:
            ok, fr = cap.retrieve()
            g = cv2.cvtColor(cv2.resize(fr, (W // 4, H // 4)), cv2.COLOR_BGR2GRAY)
            sharp.append(cv2.Laplacian(g, cv2.CV_64F).var())
            lum.append(g.mean()); clip_hi.append((g > 250).mean()); clip_lo.append((g < 8).mean())
            if prev is not None:
                p0 = cv2.goodFeaturesToTrack(prev, 150, 0.01, 8)
                if p0 is not None:
                    p1, st, _ = cv2.calcOpticalFlowPyrLK(prev, g, p0, None)
                    good = st.ravel() == 1
                    if good.sum() > 10:
                        d = (p1[good] - p0[good]).reshape(-1, 2)
                        m, _ = cv2.estimateAffinePartial2D(p0[good], p1[good])
                        if m is not None:
                            shake.append(np.hypot(m[0, 2], m[1, 2]))
            prev = g
        i += 1
    # jitter = high-frequency part of camera motion (shake) vs smooth pan
    s = np.array(shake) if shake else np.zeros(1)
    jitter = float(np.abs(np.diff(s)).mean()) if len(s) > 2 else 0.0
    dur = n / fps
    rows.append("\t".join(map(str, [name, f"{dur:.1f}", f"{W}x{H}", f"{np.median(sharp):.0f}", f"{np.percentile(sharp,10):.0f}",
                                    f"{s.mean():.2f}", f"{jitter:.2f}", f"{np.mean(lum):.0f}",
                                    f"{np.mean(clip_hi)*100:.1f}", f"{np.mean(clip_lo)*100:.1f}"])))
    # strip of 4 frames
    frames = []
    for t in (0.08, 0.35, 0.65, 0.92):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * t))
        ok, fr = cap.read()
        if ok:
            h = 300; w = int(fr.shape[1] * h / fr.shape[0])
            frames.append(cv2.resize(fr, (w, h)))
    if frames:
        strip = np.hstack(frames)
        cv2.putText(strip, f"{name} {dur:.0f}s", (6, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        cv2.imwrite(f"{out}/strips/{name}.jpg", strip, [cv2.IMWRITE_JPEG_QUALITY, 80])
    print(name, flush=True)

open(f"{out}/qc.tsv", "w").write(
    "name\tdur\tres\tsharp_med\tsharp_p10\tmotion\tjitter\tluma\thi_clip%\tlo_clip%\n" + "\n".join(rows) + "\n")
