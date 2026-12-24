Santa x SPACE CAB clip. `export WORK=<scratch dir>`, footage in `$WORK/../foot/<clip>.mov`, LUT `hlg.cube` copied to `$WORK`, voice takes in `$WORK/aud/{raw,s3b}.wav`.
Order: `track.py 0..4` (1080p proxies in `$WORK/trk`) > `cam.py` > `join.sh` > `gfx.sh` > `voice.sh` > `mix.py` > `node sp.js all k 4` > `node render.js k` (k = 0..3) > `comp.sh out.mp4`. `node boards.js` makes the boards.
Shots: 5893 (opening, side view), 5874 (roof), 5872 (bonnet), 5882 (pickup bed). Slow-motion shots use a fractional source step in `cam.py`. `vocut.wav` = finished voice track.
