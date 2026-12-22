# street things: cafe tables, a poster column, a post box, crates, planters, a suitcase, a pram, a ladder
import os,sys; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_); from hand2 import *
studio(900,900,40); F=lambda n,c,r=.6,**k: flat('th_'+n,c,r,use=False,**k)
gr=F('green',(.035,.12,.07),.45); ye=F('post',(.62,.36,.02),.4); wd=F('wood',(.3,.17,.075),.75); ir=F('iron',(.05,.05,.05),.5); cr=F('cream',(.6,.54,.4)); rd=F('red',(.36,.035,.02),.5); bl=F('blue',(.05,.14,.27),.5); lf=F('leaf',(.09,.2,.05),.9); og=F('orange',(.6,.22,.02),.6); le=F('leather',(.2,.075,.025),.5); pk=F('pink',(.55,.16,.2),.7); te=F('terra',(.36,.13,.06),.8)
def box(m,c,s,rz=0):
    x,y,z=[a/2 for a in s]; q=np.array([(i*x,j*y,k*z) for k in(-1,1) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]); R_=np.array([[math.cos(rz),-math.sin(rz),0],[math.sin(rz),math.cos(rz),0],[0,0,1]]); v=q@R_.T+np.array(c); bag(m).add(v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],v,(1,1,1,1),NOW,(.5,.5,0))
def T(m,p,q,pr,M=28): turned(m,p,q,pr,M=M,wob=0)
def cafe():
    T(ir,(0,0,0),(0,0,.72),[(0,.2),(.03,.2),(.06,.03),(1,.03)]); T(cr,(0,0,.72),(0,0,.75),[(0,.33),(1,.33)])
    T(rd,(.1,.05,.75),(.1,.05,.86),[(0,.03),(1,.035)],12)
    for a,m in((.3,gr),(2.7,gr),(4.6,gr)):
        x,y=.68*math.cos(a),.68*math.sin(a); T(m,(x,y,.43),(x,y,.455),[(0,.2),(1,.2)]); [tube(m,[(x+.15*math.cos(a+b),y+.15*math.sin(a+b),.43),(x+.2*math.cos(a+b),y+.2*math.sin(a+b),0)],.012,6) for b in(.7,2.3,3.9,5.5)]; ux,uy=math.cos(a),math.sin(a)
        tube(m,[(x+ux*.17-uy*.17,y+uy*.17+ux*.17,.44),(x+ux*.24-uy*.17,y+uy*.24+ux*.17,.8),(x+ux*.28,y+uy*.28,.88),(x+ux*.24+uy*.17,y+uy*.24-ux*.17,.8),(x+ux*.17+uy*.17,y+uy*.17-ux*.17,.44)],.014,6)
def column():
    T(gr,(0,0,0),(0,0,4.1),[(0,.72),(.05,.72),(.06,.62),(.14,.62),(.15,.66),(.165,.6),(.74,.6),(.75,.72),(.79,.8),(.8,.74),(.83,.66),(.9,.4),(.95,.12),(.97,.07),(1,.01)],40)
    for i,(m,z,h) in enumerate(((cr,.75,1.15),(rd,1.95,.95),(bl,.8,1.),(og,1.9,1.),(pk,.72,1.2),(cr,2.,.85))):
        a0=i//2*2.1+.1; k=10; V_=[(.612*math.cos(a0+1.5*j/k),.612*math.sin(a0+1.5*j/k),zz) for zz in(z,z+h) for j in range(k+1)]; bag(m).add(np.array(V_),[(j,j+1,k+2+j,k+1+j) for j in range(k)],np.array(V_),(1,1,1,1),NOW,(.5,.5,0),True)
def post(): box(ye,(0,0,.95),(.42,.32,.85)); box(ir,(0,-.165,1.2),(.26,.01,.035)); box(cr,(0,-.165,1.),(.2,.01,.14)); T(ir,(0,0,0),(0,0,.53),[(0,.12),(.05,.12),(.07,.05),(1,.05)]); box(ye,(0,0,1.4),(.47,.37,.05))
def crates():
    for x,y,z,m,rz in((0,0,0,og,.1),(.62,.05,0,lf,-.08),(.3,.02,.3,rd,.25)):
        for s in(-1,1):
            for k in range(3): c,s_=math.cos(rz),math.sin(rz); box(wd,(x-s*.19*s_,y+s*.19*c,z+.05+k*.085),(.56,.016,.065),rz); box(wd,(x+s*.28*c,y+s*.28*s_,z+.05+k*.085),(.016,.38,.065),rz)
        box(wd,(x,y,z+.02),(.54,.36,.02),rz); r=random.Random(int(x*9)+3); [blob(m,(x+r.uniform(-.21,.21),y+r.uniform(-.13,.13),z+.2+r.uniform(0,.06)),.05) for _ in range(34)]
def planter():
    T(te,(0,0,0),(0,0,.5),[(0,.2),(.8,.29),(.82,.33),(1,.33)]); r=random.Random(5); [blob(lf if r.random()<.72 else pk,(r.gauss(0,.15),r.gauss(0,.15),.58+abs(r.gauss(0,.17))),r.uniform(.045,.085)) for _ in range(90)]
def suitcase(): box(le,(0,0,.27),(.62,.2,.44)); [box(cr,(x,0,.27),(.035,.208,.447)) for x in(-.18,.18)]; tube(ir,[(-.09,0,.49),(-.07,0,.55),(.07,0,.55),(.09,0,.49)],.014,8)
def pram():
    k=16; V_=[(.42*math.cos(t)*(1-.25*q),.24*(1-.3*q)*math.sin(t),.78-.3*q) for q in(0,.35,.7,1) for t in np.linspace(0,2*math.pi,k,endpoint=False)]; bag(bl).add(np.array(V_),[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(3) for j in range(k)]+[tuple(3*k+j for j in range(k))],np.array(V_),(1,1,1,1),NOW,(.5,.5,0),True)
    H=[(.02+.4*math.sin(a)*math.cos(b)*1.,.24*math.sin(b),.78+.4*math.cos(a)*math.cos(b)) for a in np.linspace(0,1.45,8) for b in np.linspace(-1.5,1.5,11)]; bag(bl).add(np.array(H),[(i*11+j,i*11+j+1,(i+1)*11+j+1,(i+1)*11+j) for i in range(7) for j in range(10)],np.array(H),(1,1,1,1),NOW,(.5,.5,0),True)
    for x in(-.28,.28):
        for y in(-.23,.23): tube(ir,[(x+.17*math.cos(a),y,.18+.17*math.sin(a)) for a in np.linspace(0,2*math.pi,25)],.014,6); [tube(cr,[(x,y,.18),(x+.16*math.cos(a),y,.18+.16*math.sin(a))],.005,4) for a in np.linspace(0,6.28,9)[:-1]]
        tube(ir,[(x,-.23,.18),(x,.23,.18)],.012,6); tube(ir,[(x,0,.18),(x*.5,0,.5)],.014,6)
    tube(ir,[(-.36,-.16,.72),(-.66,-.16,.98),(-.66,.16,.98),(-.36,.16,.72)],.014,8)
def ladder(): [tube(wd,[(-.6,y,0),(.1,y*.8,3.1)],.03,6) for y in(-.24,.24)]; [tube(wd,[(-.6+.7*t,-.24+.05*t,3.1*t),(-.6+.7*t,.24-.05*t,3.1*t)],.018,6) for t in np.linspace(.08,.94,10)]
for nm in('cafe','column','post','crates','planter','suitcase','pram','ladder'):
    BAG.clear(); b4=set(bpy.data.objects); globals()[nm](); flush(False)
    for o in bpy.data.objects:
        if o not in b4: o['thing']=nm; o.name='TH_'+nm+'_'+o.name
bpy.ops.wm.save_as_mainfile(filepath=H_+'/things.blend'); print('SHOT things')
