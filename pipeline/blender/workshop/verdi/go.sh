export MINI=${MINI:-$(cd "$(dirname "$0")/.." && pwd)}
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; for v in $1; do $B -b --factory-startup --python scene.py -- $v ${2:-.3} 2>&1 | grep -E 'SHOT|Error|line ' & done; wait
