20 s vertical ad: cars 7+ years old, Isuzu helps 20,000 baht (do not say "รถเก่าแลกใหม่": that is the government scheme).
`export WORK=<scratch>` with footage in `$WORK/raw/<HHMMSS>.mp4` (Drive folder of 26 Oct) and dirs `$WORK/w/f`.
Order: `bash base.sh`, `python3 mix.py`, `node ov.cjs $WORK/w/f all k 4` (k = 0..3), `bash fin.sh ../out/<name>.mp4`. Stills: `node ov.cjs <dir> <sec>...`; boards: `node boards.cjs <stills as jpg> ../boards`.
