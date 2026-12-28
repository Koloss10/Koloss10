# q.sh film F samples "K:0-42 ..."
cd "$VIDEO_ROOT"; for q in $4; do bv/bin/python $1/sc.py $1 ${q%%:*} $2 $3 2 ${q##*:} 2>&1 | grep -E --line-buffered "^@|Error|line" ; done; echo CHAIN-END
