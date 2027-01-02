New Year 2570 greeting: 4 presenters, one story, 50.6 s.
`export WORK=<scratch>` with footage in `$WORK/raw/{9361,9377,9380,9387}.mov`, face tracks in `$WORK/an/face<clip>.json` (`[t,x,y,w]` in 1080x1920 px).
Order: edit `edl.py` (cuts, captions, effects), then `python3 edl.py`, `python3 cam.py 0 .. 13 grid`, `python3 mix.py`, `bash render.sh out.mp4`, `node boards.cjs`. Stills: `node ov.cjs still <sec>`.
Plate blur boxes for clip 9380 are hand-set in `cam.py`; re-check them if those cuts change.

25 s version: same steps with `VAR=short` exported and a separate `WORK`; `cam.py 0 .. 8 grid`.
Boss Max versions: `VAR=en` / `VAR=th`, `cam.py 0 .. 9 grid`, extra footage 9412 9414 9417 9418 9420 9424 9425 9426.
35 s versions led by Boss Max: `VAR=en35` / `VAR=th35` (also needs 9411). `VAR=en35e` / `VAR=th35e`: same length, the four presenters get exactly 140 frames each and Boss Max the rest.
`VAR=en35s` / `VAR=th35s`: the first 35 s cut plus the pink-jacket presenter's full wish (40.3 s).
`VAR=en35f` / `VAR=th35f`: that cut trimmed back to 35 s (her scene kept).
`VAR=en35g`: en35f with two of Boss Max's English scenes swapped for Thai ones.
`VAR=en35h`: en35g without the paper-slip scene (9425 instead).
`VAR=en35n`: en35h without the translation subtitles at the bottom.
`VAR=en35t`: en35n closing with Boss Max's Thai thank-you.
`VAR=en35k`: en35t with logo and captions moved inside TikTok's safe zone.
