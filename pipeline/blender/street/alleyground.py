import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from hand2 import *
studio(800,800,16); grey=cardmat('greyboard',(.4,.37,.32),(.25,.23,.2)); birch=woodmat('birch'); X=(1,0,0); Y=(0,1,0); Z=(0,0,1)
stick(birch,(0,-5.6,-.25),(0,17,-.25),12.4,.26,(0,0,1),tint=(.3,.22,.17),j=.15); layer(grey,(-3.4,-5.4,-.19),X,Y,Z,6.8,21.5,lambda a,f:0*a,.05,(),(.06,.055,.05,.95),.5,.5,2.)
y=-5.35
while y<15.8:      # old paving, laid across; it dips to a gutter down the middle
    h=UR(.5,.72); x=-3.3+UR(-.2,0)
    while x<3.3:
        w=UR(.6,1.15); q=UR(.7,1.2); c=x+w/2
        if abs(c)>.2 or True: layer(grey,(x+.012,y,-.02-.07*math.exp(-(c/.7)**2)+G(.012)),X,Y,Z,round(w-.03,3),round(h-.03,3),lambda a,f:.007*sn(a+f,x),.07,(),(.27*q,.24*q,.2*q,UR(.7,.9)),.15,.15,UR(0,40),edgewob=.016)
        x+=w
    y+=h
flush(False); bpy.ops.wm.save_as_mainfile(filepath=S+'/lab/street/parts/alleyground.blend'); print('SHOT saved alleyground')
