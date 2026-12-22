export MINI=${MINI:-$(cd "$(dirname "$0")/.." && pwd)}
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; p(){ $B -b --factory-startup --python paint.py -- "$@" 2>&1 | grep -E 'PAINTED|Error|line '; }
SK=skin=cdab92
p plaid plaid $SK top=6b6657 bot=4b4a48 tee=b9b3a4 hair=4a3b2e shoe=2f2823 & p kana1 kana1 $SK top=8d8a80 bot=55534f trim=55534f shoe=2f2823 hair=3a2d24 &
p man man $SK top=b4b2a8 bot=4d4840 trim=3f4147 hair=2b231d shoe=26211d & p walker walker $SK top=5a6066 bot=5a6066 hair=6e5a42 shoe=2f2823 &
p suit suit $SK top=55575a bot=55575a trim=34302e tee=b9b3a4 hair=332a22 shoe=211d1a & p plaid plaid2 $SK top=59616a bot=6a6152 tee=8f8a7c hair=7a7468 shoe=2f2823 &
wait
p kana1 kana3 $SK top=6d5f52 bot=6d5f52 trim=6d5f52 shoe=2f2823 hair=6b6055 & p suit suit2 $SK top=6f6656 bot=6f6656 trim=4a4038 tee=b9b3a4 hair=8b867c shoe=2f2823 & wait
