Santa x CAB4 clip. `export WORK=<scratch dir>`, footage in `$WORK/../foot/<clip>.mov`, LUT `hlg.cube` copied to `$WORK`, takes in `$WORK/aud/{raw,hook}.wav`.
Order: `track.py 0..4` (1080p proxies in `$WORK/trk`) > `cam.py` > `join.sh` > `gfx.sh` > `voice.sh` > `mix.py` > `node sp.js all k 4` > `node render.js k` (k = 0..3) > `comp.sh out.mp4`. `node boards.js` makes the boards.
