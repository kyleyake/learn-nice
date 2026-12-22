export MINI=${MINI:-$(cd "$(dirname "$0")/.." && pwd)}
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; i=0
while read g || [ -n "$g" ]; do $B -b --factory-startup --python build.py -- $g b$i 2>&1 | grep -E 'SHOT|Error|line ' & i=$((i+1)); done < groups.txt; ($B -b --factory-startup --python ground.py 2>&1 | grep -E 'SHOT|Error|line ') & $B -b --factory-startup --python cars.py 2>&1 | grep -E 'SHOT|Error|line ' & wait
