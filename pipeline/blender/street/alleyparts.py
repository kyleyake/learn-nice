exec(open('/private/tmp/claude-502/s/977834780994/scratchpad/lab/props/mk.py').read()); sc=fresh(800,800,16); exec(open(S+'/lab/street/awnlib2.py').read())
# washing on a line across the lane: thin cloth pinned over a thread, each piece hangs its own way
thread=yarnmat('thread',(.55,.5,.4)); peg=wood('peg',(.6,.42,.24))
def line(y,z,items,sag=.16):
    f=lambda x: z-sag*(1-(x/2.35)**2); curves(np.array([[(x,y+.01*math.sin(x*3),f(x)) for x in np.linspace(-2.35,2.35,60)]]),.012,thread,'ln'); x=-1.75
    for kind,c,w,h in items:
        nu,nv=46,40; P=np.zeros((nu,nv,3)); uv=np.zeros((nu,nv,2)); p1,p2=U(0,6),U(0,6); k=U(5,8)
        for i in range(nu):
            u=i/(nu-1)
            for j in range(nv):
                v=j/(nv-1); wd=w; xx=x+u*w
                if kind=='shirt': wd=w*(1. if v>.34 else 1.5-.2*v); xx=x+w/2+(u-.5)*wd
                P[i,j]=(xx+.02*math.sin(v*4+p1),y+.055*v**.6*math.sin(u*k*2+p1+v*1.2)+.03*v*math.sin(u*k*4.3+p2),f(xx)-v*h-.035*math.sin(math.pi*u)*(1-v)-.02*v*math.sin(u*9+p2)); uv[i,j]=(u,v)
        n='cl%g'%U(0,9); m=cottonmat(n,[0,.999],c,c,99); grid(P,m,uv,.007)
        for q in (.06,.94): bar((x+q*w,y-.02,f(x+q*w)+.05),(x+q*w,y-.02,f(x+q*w)-.1),.03,.05,peg)
        x+=w+U(.12,.28)
W=(.66,.62,.52); line(2.6,6.5,[('sheet',W,1.25,1.35),('shirt',(.12,.2,.3),.55,.8),('sheet',(.45,.12,.09),.62,.7)]); line(6.4,7.7,[('shirt',W,.55,.8),('shirt',(.5,.36,.12),.55,.75),('sheet',(.5,.55,.55),1.15,1.2)],.2); line(9.6,6.1,[('sheet',W,.9,.9),('sheet',(.2,.27,.2),.8,.8),('shirt',W,.5,.7)])
ironp=plain('iron',(.03,.035,.036),.6,.3,40,.1,.003); milk=plain('milk',(.74,.68,.55),.35,.5,30,.05,.002,.05,.4)
def wl(x,y,z,s): wire([(x,y,z-.35),(x+s*.12,y,z-.12),(x+s*.4,y,z+.1),(x+s*.55,y,z)],.022,ironp); wire([(x,y,z-.45),(x,y,z+.1)],.03,ironp); g=lathe([(.001,-.3),(.09,-.28),(.12,-.17),(.09,-.05),(.05,-.02)],milk,40); g.location=(x+s*.55,y,z); h=lathe([(.14,-.05),(.05,.02),(.02,.05),(.001,.05)],ironp,32); h.location=(x+s*.55,y,z)
wl(-2.42,1.0,3.75,1); wl(2.42,7.6,3.75,-1)
bpy.context.view_layer.update(); bpy.ops.wm.save_as_mainfile(filepath=S+'/lab/street/parts/alley.blend'); print('SHOT saved alley')
