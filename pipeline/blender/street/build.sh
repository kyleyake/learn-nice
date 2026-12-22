B=/Applications/Blender.app/Contents/MacOS/Blender; g(){ grep -E 'SHOT|Error|line '; }; b(){ $B -b --factory-startup --python "$@" 2>&1 | g; }
case $1 in
houses) NAME=h1 KIND=cafe CLOSED=2 HALF=3 SIGN=CAFÉ TRIMC=.56,.5,.39 WALL=.56,.3,.075 SHUT=.075,.17,.2 SHOPC=.07,.16,.27 LIT=9 SEED=3 CROOK=1,1 BALC=0 b house.py &
NAME=h2 KIND=fruit CLOSED=8 HALF=4 SIGN=PRIMEURS EX=2.45 TRIMC=.5,.42,.31 WALL=.47,.165,.09 SHUT=.085,.2,.13 SHOPC=.07,.15,.095 LIT=7 SEED=11 CROOK=4,-1 b house.py &
NAME=h3 KIND=cloth CLOSED=3 HALF=1 SIGN=MERCERIE MIR=-1 TRIMC=.6,.56,.47 WALL=.56,.4,.2 SHUT=.13,.17,.21 SHOPC=.24,.06,.045 LIT=9 SEED=23 CROOK=5,1 b house.py &
NAME=h4 BALC=0 EX=2.45 MIR=-1 SIGN=TABAC WALL=.42,.12,.07 TRIMC=.5,.43,.32 SHUT=.13,.2,.13 SHOPC=.06,.11,.09 CLOSED=0,5 HALF=7 SEED=31 b house.py &
NAME=h5 KIND=cafe SIGN=VINS WALL=.6,.42,.16 TRIMC=.52,.46,.36 SHUT=.2,.1,.06 SHOPC=.16,.05,.04 CLOSED=1 HALF=5 SEED=47 b house.py & wait;;
rest) b ground.py & b props.py & (for k in brush hedge; do b plants.py -- $k; done) & (for k in sponge tissue; do b plants.py -- $k; done) & wait;;
esac
