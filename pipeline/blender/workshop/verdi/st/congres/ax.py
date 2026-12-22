import json,math,os; import numpy as np
_H=os.path.dirname(os.path.abspath(__file__)); AX=np.array(json.load(open(_H+'/axis.json'))); _l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(AX,axis=0),axis=1))]
def at(s,off=0,z=0):      # s metres from the station end, off>0 = east side
    i=min(max(int(np.searchsorted(_l,s,'right'))-1,0),len(AX)-2); d=(AX[i+1]-AX[i])/(_l[i+1]-_l[i]); p=AX[i]+d*(s-_l[i]); return np.array([p[0]-d[1]*off,p[1]+d[0]*off,z])
def hd(s): a=at(s)-at(s-.5); return math.atan2(a[1],a[0])       # heading, walking south
