# sheet.sh out.jpg cols times.. : base+overlay stills
O=$1;C=$2;shift 2
[ -f $WORK/base/all.mp4 ] && [ -z "$(find $WORK/base -name '[0-9]*.mp4' -newer $WORK/base/all.mp4)" ] || { (cd $WORK/base; ls [0-9]*.mp4 | sed "s/.*/file '&'/" >l.txt; ffmpeg -v error -y -f concat -i l.txt -c copy all.mp4); }
rm -rf $WORK/sh;mkdir -p $WORK/sh;i=10
for t in $@; do ( f=$(printf %05d $(python3 -c "print(round($t*30))"));ffmpeg -v error -y -ss $t -i $WORK/base/all.mp4 -i $WORK/ov/$f.png -filter_complex "[0][1]overlay,scale=360:-1" -frames:v 1 $WORK/sh/$i.png)& i=$((i+1)); [ $((i%4)) = 0 ] && wait;done;wait
ffmpeg -v error -y -pattern_type glob -i "$WORK/sh/*.png" -vf "tile=${C}x$(( ($#+C-1)/C ))" -frames:v 1 $O
