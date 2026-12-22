B=/Applications/Blender.app/Contents/MacOS/Blender; p(){ $B -b --factory-startup --python paint.py -- "$@" 2>&1 | grep -E 'NOSE|PAINTED|Error|line '; }
p plaid plaid top=a57a34 bot=4a5870 hair=5b3a25 shoe=4a3020 skin=d9ad90 & p kana1 kana1 top=93402f bot=cfc3aa trim=3b2a22 shoe=3b2a22 hair=3a2217 skin=d9ad90 &
p kana2 kana2 top=d3d0c4 bot=40597a trim=8a4a2a shoe=6d5236 hair=6b4526 skin=d9ad90 & p walker walker top=4d7468 bot=2e3a4a hair=a88a50 shoe=5e2a24 skin=d9ad90 &
p man man top=b9c5cc bot=5c5145 trim=8c2f2a hair=20160f shoe=2a1c14 skin=d9ad90 & p suit suit trim=4a2626 top=666b73 bot=666b73 hair=33241a shoe=21181a skin=d9ad90 &
[ -f raw/skirt.blend ] && p skirt skirt top=e8e0d0 bot=7a2f33 hair=5a3520 shoe=241a18 skin=d9ad90 & [ -f raw/beach.blend ] && p beach beach & wait
