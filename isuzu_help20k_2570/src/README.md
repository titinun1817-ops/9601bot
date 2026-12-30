20 s vertical ad: cars 7+ years old, Isuzu helps 20,000 baht (do not say "รถเก่าแลกใหม่": that is the government scheme).
`export WORK=<scratch>` with footage in `$WORK/raw/<HHMMSS>.mp4` (Drive folder of 26 Oct) and dirs `$WORK/w/f`.
Order: `bash base.sh`, `python3 mix.py`, `node ov.cjs $WORK/w/f all k 4` (k = 0..3), `bash fin.sh ../out/<name>.mp4`. Stills: `node ov.cjs <dir> <sec>...`; boards: `node boards.cjs <stills as jpg> ../boards`.

Soft version (v2, chat bubbles): `export V=2 OV=ov2.html`, then `base2.sh`, `mix.py`, `ov.cjs $WORK/w/f2 all k 4`, `fin.sh`; boards: `boards2.cjs`.

Kinetic version (v3, every word moves according to its meaning): `export V=3 OV=ov3.html`, reuses `base2.sh`; `mix.py`, `ov.cjs $WORK/w/f3 all k 4`, `fin.sh`; boards: `boards3.cjs`.

3D gold version (v4): `export V=4`, reuses `base2.sh`; `mix.py`; `ov4.cjs $WORK/w/f4 all k 4 $WORK/w/sub4` (k = 0..3); `blur4.py $WORK/w/sub4 $WORK/w/f4`; `fin.sh`; boards: `boards4.cjs`.
