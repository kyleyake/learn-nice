export MINI=${MINI:-$(cd "$(dirname "$0")/../.." && pwd)}
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}; p(){ $B -b --factory-startup --python people.py -- "$@" 2>&1 | grep -E 'PAINTED|Error|line '; }
SK=skin=dcae8c
p plaid n_sailor $SK top=e3dac4 stripe=2f4a6d tee=e3dac4 bot=4b6078 hair=4a2f1e shoe=5b3a26 hat=beret,8a3f38 &
p walker n_dress $SK top=c9a55c bot=c9a55c skirt=c9a55c,.5 hair=5a3420 shoe=8e3a2c hat=sun,d9c59a,8a3f38 &
p suit n_suit $SK top=5c7682 bot=5c7682 trim=8a3f38 tee=e6dfcd hair=33241a shoe=4a2d1e hat=fedora,b99a6a,5b3a26 & wait
p man n_waiter $SK top=e6e0d2 bot=2c3038 trim=2c3038 hair=2b1c14 shoe=231a16 apron=ece6d8 & 
p suit n_coat $SK top=a4694a bot=5a5148 trim=2f4a6d tee=e6dfcd hair=7d6f60 shoe=3a2820 coat=a4694a,.52 hat=fedora,5a5148,2c3038 &
p plaid n_worker $SK top=5b8070 tee=d8cba8 bot=8a6f4a hair=8d8578 shoe=4a2d1e hat=cap,7c4a35 &
p walker n_dress2 $SK top=98483c bot=98483c skirt=98483c,.46 hair=b08a4a shoe=2f3a4a & wait
