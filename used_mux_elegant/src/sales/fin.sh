o=$1;S=$2;for k in 0 1 2 3; do echo "file film${S}_$k.mp4"; done > l$S.txt
ffmpeg -v error -y -f concat -safe 0 -i l$S.txt -i mix$S.wav -map 0:v -map 1:a -c:v libx264 -preset medium -profile:v main -level 4.1 -crf 19 -maxrate 12M -bufsize 22M -pix_fmt yuv420p -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart $o
ffmpeg -v error -i $o -f null - && echo decode-ok
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size -of csv=p=0 $o
ffmpeg -nostats -hide_banner -i $o -af ebur128=peak=true:framelog=quiet -f null - 2>&1 | grep -E " I:|Peak:"
