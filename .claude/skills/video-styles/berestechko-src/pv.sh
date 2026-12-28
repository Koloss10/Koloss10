# pv.sh film "K:frames ..." 
cd "$VIDEO_ROOT"; for q in $2; do timeout 100 bv/bin/python $1/sc.py $1 ${q%%:*} ${3:-.4} 8 2 ${q##*:} 2>&1 | grep -E "^@|Error|line" | tail -5; done
