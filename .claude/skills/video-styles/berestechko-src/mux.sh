cd "$VIDEO_ROOT"/$1; mkdir -p out; for k in 0 1 2 3 4 5 6 7; do echo "file seg_0$k.mp4"; done > l.txt
ffmpeg -v error -y -f concat -safe 0 -i l.txt -i w.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart out/$2.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames -of csv=p=0 out/$2.mp4; ls -la out/$2.mp4
ffmpeg -v error -y -i out/$2.mp4 -vf "fps=1/3.2,scale=216:-1,tile=12x2" -frames:v 1 sheet.png
ffmpeg -hide_banner -i out/$2.mp4 -vf blackdetect=d=0.3:pic_th=.98,freezedetect=n=0.0005:d=0.6 -an -f null - 2>&1 | grep -E "black_start|freeze_start"
