Altis 2020 clips (review + promo, customer delivery). Real voices only, no TTS.
Run in a work dir next to `dl/` (Drive footage as IMG_xxxx.MOV) with `Kanit-*.ttf` and `logo05.png` from `../../used_dmax_2021`.
Order: `ext.py` (cut 4K) > `blur.py` (plates) > `voice.py` > `mix.py 1|2` > `node ov.cjs <clip> <k> 4` (k=0..3) > `comp.py <clip> <k>` > `fin.sh <clip> out.mp4`. `boards.py` + `bshot.cjs` make the boards.
Captions and timings: `caps.js`. Shot list: `edl.py`.
Customer names are replaced with a placeholder here; finished videos and boards are git-ignored.
