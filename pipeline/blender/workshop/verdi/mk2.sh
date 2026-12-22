export MINI=${MINI:-$(cd "$(dirname "$0")/.." && pwd)}
# all three streets' buildings, four at a time
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
venv/bin/python - <<'P' | xargs -P 5 -L 1 sh -c 'cd st/$0 && '$B' -b --factory-startup --python build.py -- $1 $2 2>&1 | grep -E "SHOT|Error|line "'
import json
for k in('hugo','rivoli','congres'):
    F=json.load(open(f'st/{k}/front.json')); F.sort(key=lambda o:-o['a']); n=4 if k=='hugo' else 3
    for i in range(n): print(k,','.join(o['id'] for o in F[i::n]),f'b{i}')
P
