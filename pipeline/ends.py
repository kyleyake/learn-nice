"""Where each street starts, where it ends, and what it becomes.

For every street (not squares) take its longest connected chain, then look at both ends:
- continues as: another named street that leaves the end node heading the same way (within 40 degrees),
  e.g. Avenue Jean Medecin -> Avenue Malausséna. If the end is a junction it can cross a road first.
- meets: the other named streets at the end node (a T-junction or a crossroads).
- nothing within 8 m: a dead end (or the street leaves Nice).
The start is the end nearer Place Massena, which in Nice is usually where house numbers begin
(numbering runs away from the sea or the centre); the label says "centre end", not "number 1".
Returns {street id: [start, end]}, each [lng, lat, compass word, continues-as id or 0, [meeting ids], via id or 0]
(via: a short passage or bridge between this street and the one it becomes)."""
import math,collections,re,os
MINOR=re.compile(r'(?i)^(Passage|Escaliers?|Sentier|Allée|Traverse|Impasse|Montée|Ruelle|Placette|Pont|Tunnel|Trémie|Bretelle|Voie)\b')
CENTRE=(7.2700,43.6977)
KX=math.cos(math.radians(43.7))*111320;KY=110540
def _m(a,b):return math.hypot((b[0]-a[0])*KX,(b[1]-a[1])*KY)
def _vec(a,b):return ((b[0]-a[0])*KX,(b[1]-a[1])*KY)
def _ang(u,v):
  nu=math.hypot(*u);nv=math.hypot(*v)
  if nu<1e-6 or nv<1e-6:return 180
  c=max(-1,min(1,(u[0]*v[0]+u[1]*v[1])/(nu*nv)));return math.degrees(math.acos(c))
def _len(p):return sum(_m(p[i-1],p[i]) for i in range(1,len(p)))
def _chain(lines):
  same=lambda a,b:abs(a[0]-b[0])<1e-6 and abs(a[1]-b[1])<1e-6
  ls=[[tuple(c[:2]) for c in l] for l in lines if len(l)>1];best=[];used=set()
  for i in range(len(ls)):
    if i in used:continue
    ch=ls[i][:];used.add(i);grew=True
    while grew:
      grew=False
      for j,l in enumerate(ls):
        if j in used:continue
        # join only when the street keeps going the same way (no U-turn onto the other carriageway)
        tail=_vec(_back(ch[::-1],20),ch[-1]);head=_vec(_back(ch,20),ch[0])
        if same(ch[-1],l[0]) and _ang(tail,_vec(l[0],_back(l,20)))<100:ch+=l[1:]
        elif same(ch[-1],l[-1]) and _ang(tail,_vec(l[-1],_back(l[::-1],20)))<100:ch+=l[::-1][1:]
        elif same(ch[0],l[-1]) and _ang(head,_vec(l[-1],_back(l[::-1],20)))<100:ch=l[:-1]+ch
        elif same(ch[0],l[0]) and _ang(head,_vec(l[0],_back(l,20)))<100:ch=l[::-1][:-1]+ch
        else:continue
        used.add(j);grew=True
    if _len(ch)>_len(best):best=ch
  return best
def _back(p,d):
  """point about d metres in from p[0] along p"""
  acc=0
  for i in range(1,len(p)):
    s=_m(p[i-1],p[i])
    if acc+s>=d:t=(d-acc)/s if s else 0;return (p[i-1][0]+(p[i][0]-p[i-1][0])*t,p[i-1][1]+(p[i][1]-p[i-1][1])*t)
    acc+=s
  return p[-1]
def _compass(v):
  b=(math.degrees(math.atan2(v[0],v[1]))+360)%360
  return ['north','north-east','east','south-east','south','south-west','west','north-west'][int((b+22.5)//45)%8]
def compute(R,lines_of,rank):
  """R: streets with id, n, sq; lines_of(r) -> list of coordinate lists; rank(r) -> importance for ordering meetings."""
  G=25000;cell=collections.defaultdict(list);L={}
  for r in R:
    L[r['id']]=[[tuple(c[:2]) for c in l] for l in lines_of(r) if len(l)>1]
    for li,l in enumerate(L[r['id']]):
      for vi,(x,y) in enumerate(l):cell[(round(x*G),round(y*G))].append((r['id'],li,vi))
  byid={r['id']:r for r in R};out={};CANDS={};DIRS={}
  # squares: their outline points (densified), to catch streets that run into a square without sharing a node
  SQ={}
  for r in R:
    if not r.get('sq'):continue
    pts=[]
    for l in L[r['id']]:
      for i in range(1,len(l)):
        k=max(1,int(_m(l[i-1],l[i])//10))
        pts+=[(l[i-1][0]+(l[i][0]-l[i-1][0])*j/k,l[i-1][1]+(l[i][1]-l[i-1][1])*j/k) for j in range(k)]
    SQ[r['id']]=(0,0,pts)
  for r in R:
    if r.get('sq'):continue
    # the street's free ends: line ends that don't join another piece of the same street; take the two farthest apart
    # (copes with gaps, tram stops and dual carriageways better than one connected chain)
    own=L[r['id']];at=collections.defaultdict(list)
    for l in own:
      for q in (l,l[::-1]):at[(round(q[0][0],6),round(q[0][1],6))].append(q)
    # a line end is free unless another piece of the street carries on from it in the same direction
    # (two carriageways meeting at one node still count as an end)
    tips=[]
    for k,qs in at.items():
      for q in qs:
        ov=_vec(_back(q,20),q[0])
        if not any(o is not q and _ang(ov,_vec(o[0],_back(o,20)))<100 for o in qs):tips.append(q)
    if len(tips)<2:
      ch=_chain(own)
      if len(ch)<2:continue
      tips=[ch,ch[::-1]]
    best=None
    for i in range(len(tips)):
      for j in range(i+1,len(tips)):
        dd=_m(tips[i][0],tips[j][0])
        if best is None or dd>best[0]:best=(dd,tips[i],tips[j])
    if not best or best[0]<15:continue
    ends=[]
    for p in best[1:]:
      E=p[0];d=_vec(_back(p,60),E)   # direction travelling out of the street at this end
      seen={};
      a,b=round(E[0]*G),round(E[1]*G)
      for dx in(-1,0,1):
        for dy in(-1,0,1):
          for sid,li,vi in cell.get((a+dx,b+dy),()):
            if sid==r['id']:continue
            l=L[sid][li]
            if _m(l[vi],E)>8:continue
            bang=seen.get(sid,180)
            for q in (l[vi:],l[:vi+1][::-1]):
              if len(q)>1:bang=min(bang,_ang(d,_vec(q[0],_back(q,40))))
            seen[sid]=bang
      for sid,(gx,gy,ln) in SQ.items():
        if sid!=r['id'] and sid not in seen and min(_m(E,c) for c in ln)<25:seen[sid]=180
      cands=[(ang,sid) for sid,ang in seen.items() if ang<40 and not byid[sid].get('sq') and (rank(byid[sid])>0 or rank(r)==0)]
      # prefer a road that starts or ends here (a name change) over one passing through, then the straightest
      cands.sort(key=lambda c:(bool(MINOR.match(byid[c[1]]['n'])),c[0]>15,-rank(byid[c[1]]),c[0]))
      CANDS[(r['id'],len(ends))]=[c[1] for c in cands]
      DIRS[(r['id'],len(ends))]=d
      cont=cands[0][1] if cands else 0
      meets=sorted([s for s in seen if s!=cont],key=lambda s:(-rank(byid[s]),byid[s]['n']))[:3]
      other=best[2][0] if p is best[1] else best[1][0]
      ends.append([round(E[0],5),round(E[1],5),_compass(_vec(other,E)),cont,meets])
    out[r['id']]=ends
  # second pass: prefer a continuation that points back at us, and look through short passages/bridges
  def back_to(s,rid,E):
    return any(e[3]==rid and _m(e[:2],E)<150 for e in out.get(s,()))
  for rid,ends in out.items():
    for k,e in enumerate(ends):
      cs=CANDS.get((rid,k),[])
      mutual=[c for c in cs if back_to(c,rid,e[:2])]
      if mutual and mutual[0]!=e[3]:
        e[4]=[x for x in e[4] if x!=mutual[0]]+([e[3]] if e[3] else []);e[4]=e[4][:3];e[3]=mutual[0]
      e.append(0)
      c=e[3]
      if c and MINOR.match(byid[c]['n']) and c in out:
        far=max(out[c],key=lambda x:_m(x[:2],e[:2]))
        if far[3] and far[3]!=rid and not MINOR.match(byid[far[3]]['n']) and _m(far[:2],e[:2])<300:e[5]=c;e[3]=far[3]
  # through a small square: Rue de France -> (Placette Francis Cresci) -> Rue Masséna
  for rid,ends in out.items():
    for k,e in enumerate(ends):
      if e[3]:continue
      d=DIRS[(rid,k)];sqs=[x for x in e[4] if x in SQ]
      best=None
      for sq in sqs:
        for tid,tends in out.items():
          if tid==rid:continue
          for j,t in enumerate(tends):
            v=_vec(e[:2],t[:2]);dist=math.hypot(*v)
            if dist<10 or dist>130 or _ang(d,v)>35:continue
            if min(_m(t[:2],c) for c in SQ[sq][2])>25:continue
            td=DIRS[(tid,j)]
            if _ang(d,(-td[0],-td[1]))>35 or MINOR.match(byid[tid]['n']):continue
            if best is None or dist<best[0]:best=(dist,tid,sq,j)
      if best:
        e[3]=best[1];e[5]=best[2]
        t=out[best[1]][best[3]]
        if not t[3]:t[3]=rid;t[5]=best[2]
  # passages work both ways: if A becomes B via a passage, B's end there becomes A
  for rid,ends in out.items():
    for e in ends:
      if e[3] and e[5] and e[3] in out:
        t=min(out[e[3]],key=lambda x:_m(x[:2],e[:2]))
        if not t[3] or t[3]==e[5]:t[3]=rid;t[5]=e[5]
  for rid,ends in out.items():
    # start = the end nearer the centre
    if _m(ends[1][:2],CENTRE)<_m(ends[0][:2],CENTRE):ends.reverse()
  return out
