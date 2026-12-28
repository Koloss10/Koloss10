cd "$VIDEO_ROOT"
if [ $1 = a ]; then bash q.sh f1 .6 10 "V:0-44"; bash q.sh f1 .5 9 "W:0-100 U:0-52"; bash q.sh f2 .5 10 "H:0-60 V:0-60 U:0-92"; else bash q.sh f1 .5 9 "N:0-140 B:0-128"; bash q.sh f2 .5 10 "S:0-84 N:0-86"; fi; echo ALL-END
