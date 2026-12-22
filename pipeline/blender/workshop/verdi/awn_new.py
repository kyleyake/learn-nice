def awn(f,u0,u1,v,d,c,drop=.55,stripe=False,val=None,txt=None,ext=1.,sw=.3):   # canvas on a roller: striped, sun-faded, stained where the rain runs off
    cr=(.62,.56,.43); c=A3(*c); W=u1-u0; turned(tin_,f.p(u0-.03,v+.03,.1),f.p(u1+.03,v+.03,.1),[(0,.085),(.01,.1),(.99,.1),(1,.085)],M=14,wob=0)
    d0,dr=d,drop; d=max(.16,d*ext); drop=max(.1,drop*ext); m=bag(cloth); J=12; nb=max(1,round(W/2.2)); ph=UR(0,6); ns=max(2,round(W/sw)); ns+=1-ns%2; sub=max(2,int(W/ns/.05)); sl=math.hypot(d,drop); st_u=[(UR(u0,u1),UR(.05,.16),UR(.1,.32)) for _ in range(int(W*2.2))]; hv=.34 if txt else .24
    def sag(t,q): return math.sin(math.pi*q)*(.03+.06*abs(math.sin(math.pi*nb*t)))*ext
    def shade(u,q,b): k=1-sum(a*math.exp(-((u-x)/w)**2) for x,w,a in st_u)*(q**1.5)*.8-.16*math.exp(-q/.07); g=.3*q*(1-.4*math.sin(u*2.1+ph)**2); return tuple((b*(1-g)+A3(.62,.56,.46)*g)*k)+(1,)
    for s in range(ns):
        b=A3(*cr) if stripe and s%2 else c; V_=[];gp=[];wa=[]
        for i in range(sub+1):
            t=(s+i/sub)/ns; u=u0+W*t
            for j in range(J+1): q=j/J; V_.append(f.p(u,v-drop*q-sag(t,q)-q*.02*math.sin(u*7.3+ph),.06+(d-.06)*q)); gp.append((u,sl*q,0)); wa.append(shade(u,q,b))
        m.add(V_,[(i*(J+1)+j,(i+1)*(J+1)+j,(i+1)*(J+1)+j+1,i*(J+1)+j+1) for i in range(sub) for j in range(J)],np.array(gp),(1,1,1,1),np.array(wa),(.5,.5,0),True)
        if s: tube(cloth,[np.array(p)+Zv*.003 for p in V_[:J+1]],.005,4,wash=(*(b*.75),1))
        V_=[];gp=[];wa=[]; vb=A3(*val) if val else (c if txt else b)       # the hanging edge, one scallop to a stripe
        for i in range(9):
            u=u0+W*(s+i/8)/ns; z=v-drop-hv-.075*math.sin(math.pi*i/8)
            for j in range(5): q=j/4; V_.append(f.p(u,(v-drop+.01)*(1-q)+z*q,d+.012+.02*q*math.sin(u*4.3+ph)+.012*q)); gp.append((u,.3*q,0)); wa.append(tuple(vb*(.93-.14*q*(1+math.sin(u*9))/2))+(1,))
        m.add(V_,[(i*5+j,(i+1)*5+j,(i+1)*5+j+1,i*5+j+1) for i in range(8) for j in range(4)],np.array(gp),(1,1,1,1),np.array(wa),(.5,.5,0),True); tube(cloth,[V_[i*5+4] for i in range(9)],.011,5,wash=(*(cr if (not stripe or txt or not s%2) else c),1))
    tb(f.p(u0,v-drop,d),f.p(u1,v-drop,d),.028)
    for u in(u0+.12,u1-.12):      # folding arms
        s_=1 if u<(u0+u1)/2 else -1; e=f.p(u+s_*.34*(1.3-ext),v-drop*.5-.2,.05+(d-.05)*.45); tb(f.p(u,v-.18,.04),e,.02); tb(e,f.p(u,v-drop-.03,d-.03),.02); blob(iron,e,.03)
    txt and sign(f,txt,(u0+u1)/2,v-drop-hv*.62,min(.2,W/len(txt)*1.25),d+.04,letter,'Supplemental/Didot.ttc')
