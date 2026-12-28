cd "$VIDEO_ROOT"/$1; for k in $2; do python3 film.py r $k 8 2>&1 | grep -E "seg|Error|line"; done; echo CMP-END
