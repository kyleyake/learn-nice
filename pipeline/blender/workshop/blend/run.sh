export MINI=${MINI:-$(cd "$(dirname "$0")/.." && pwd)}
${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender} -b --factory-startup --python $MINI/blend/mould.py -- $MINI/scans/glb/$1.glb $MINI/blend/raw/$2.blend $3 $4 $5 2>&1 | grep -E 'OBJ|MOULDED|Error|line '
