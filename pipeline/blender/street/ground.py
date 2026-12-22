import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from hand2 import *
studio(800,800,16); grey=cardmat('greyboard',(.4,.37,.32),(.25,.23,.2)); white=cardmat('whitecard',(.74,.7,.6),(.6,.55,.46)); birch=woodmat('birch'); cardw=woodmat('cardstrip',(.42,.37,.3),(.55,.5,.42),.05,.85); X=(1,0,0); Y=(0,1,0); Z=(0,0,1)
x0,x1=-11.5,17.0
stick(birch,(x0,-2.7,-.25),(x1,-2.7,-.25),12.2,.26,(0,0,1),tint=(.3,.22,.17),j=.15)
for j in range(5):
    x=x0+.25+.48*(j%2)
    while x<x1-.5: w=min(random.choice((.72,1.0,1.0,1.18,1.4))+G(.02),x1-.2-x); q=UR(.76,1.14); layer(grey,(x+.01,-4.05+j*.98,-.0+G(.013)),X,Y,Z,w-.03,.945,lambda a,f:.006*sn(a+f,x),.07,(),(.3*q,.275*q,.235*q,UR(.6,.85)),.15,.15,UR(0,40),edgewob=.014); x+=w
layer(grey,(x0+.2,-4.1,-.075),X,Y,Z,x1-x0-.4,6.,lambda a,f:0*a,.05,(),(.09,.08,.07,.9),.5,.5,2.)
x=x0+.2
while x<x1-.3: w=min(UR(2.3,3.),x1-.2-x); stick(cardw,(x+.02,-4.2,-.03),(x+w-.02,-4.2,-.03),.2,.12,(0,0,1),wash=(.36,.33,.28,.8)); x+=w
# the road: three sheets of card painted dark grey with a wide brush, the joins left as they are
e=[x0+.15,-2.4,7.1,x1-.15]
for i,(a,b) in enumerate(zip(e,e[1:])): q=(1,.86,1.1)[i]; layer(grey,(a+.012,-8.6,-.085+G(.004)),X,Y,Z,b-a-.024,4.28,lambda p,f:.008*sn(p*.5+f,i),.03,(),(.062*q,.06*q,.06*q,.97),.2,.2,i*7.+3,tint=(.3,.3,.31),edgewob=.01)
for i in range(5): layer(white,(7.75+i*.78,-7.5+G(.04),-.07),X,Y,Z,.42,2.6,lambda a,f:0*a,.008,(),(.62,.58,.48,.8),.1,.1,i*3.,edgewob=.012)
bench(); flush(False); bpy.ops.wm.save_as_mainfile(filepath=S+'/lab/street/parts/ground.blend'); print('SHOT saved ground')
