export MINI=${MINI:-$(cd "$(dirname "$0")/.." && pwd)}
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; for v in $1; do echo $v; done | xargs -P 3 -I{} sh -c 'k=${1%%_*}; w=${1#*_}; t=${w#*_}; [ $t = $w ] && t=; w=${w%%_*}; '$B' -b --factory-startup --python scene3.py -- $k $w '${2:-.25}' $t 2>&1 | grep -E "SHOT|Error|line "' _ {}
