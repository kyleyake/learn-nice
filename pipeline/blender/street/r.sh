/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup --python "$@" 2>&1 | grep -E 'SHOT|Error|line '
