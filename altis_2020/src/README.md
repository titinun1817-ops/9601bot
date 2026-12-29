Altis 2020 clips (review + promo, customer delivery). Real voices only, no TTS.
Run in a work dir next to `dl/` (Drive footage as IMG_xxxx.MOV) with `Kanit-*.ttf` and `logo05.png` from `../../used_dmax_2021`.
Order: `ext.py` (cut 4K) > `blur.py` (plates) > `voice.py` > `mix.py 1|2` > `node ov.cjs <clip> <k> 4` (k=0..3) > `comp.py <clip> <k>` > `fin.sh <clip> out.mp4`. `boards.py` + `bshot.cjs` make the boards.
Captions and timings: `caps.js`. Shot list: `edl.py`.
Customer names are replaced with a placeholder here; finished videos and boards are git-ignored.

`v2/` = "showroom reveal" cut of the review + promo clip (28.5 s). After `ext.py` + `blur.py`: BiRefNet cut-outs of the 4K stills (`cut_9118.png`, `cut_9124.png`, `caredge.webp`) > `prep.py frames` > `prep.py matte a2 a10 a11 a12` > `rvm.py a1` and `a9` > `voice3.py` > `mix3.py` > `node film.cjs <k> 4` (k=0..3) > `fin3.sh out.mp4`.
Voice uses only the second "1.6G" take.

`v4_3dtext/` = true 3D text cut (three.js 0.170 in `three/`, installed with npm). Same voice and mix as v2. `glyph.py` shapes Thai with HarfBuzz into `glyph.js`; shot `a14` is IMG_9144 from 7.58 s (second "1.6G" take, lips match); needs `prep.py matte a13 a14`. Then `node film3d.cjs <k> 4` and `fin4.sh out.mp4`.
