Used-car page: MU-X Elegant (red plate) price clip, 9:16, 36 s.
Run in a work dir with `Kanit-*.ttf` and `logo05.png` from `../../used_dmax_2021`, and the Drive photos as `dl/p/<last 3 digits>.jpg` one level up.
Order: `cut.py 514 516 518 519` (BiRefNet_lite ONNX) > trim to `c<id>.png`; photos 504/502 to `p504.jpg`/`p502.jpg` > `mix.py` > `node film.cjs <k> 4` (k=0..3) > `fin.sh out.mp4`. Boards: `node film.cjs still <times>` > `b.cjs`.
The "no-year" cut hides the engine and year chips (`#b3,#b4`) because "2.2" and "2022" conflict; the voice says neither.

`v2/` = neon night road, numbers on red plates that flip (33.5 s, same voice take, no engine or year shown). Run in a sibling work dir `w2/` next to v1's `w/`, with links to its fonts, logo, photos, `vo.mp3`, `c516.png`, `c518.png`. Order: `spin.py` (rim motion blur on c519/c514) > `mix.py` > `node film.cjs <k> 4` > `fin.sh out.mp4`.
