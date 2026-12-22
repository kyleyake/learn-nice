import sys; sys.path.insert(0,__import__('os').environ['MINI']+'/blend'); from common import *
which,out=sys.argv[sys.argv.index('--')+1:][:2]; fresh(1600,900,40); e=enamel(); N_=which.split(',')
for i,n in enumerate(N_): figure(n,((i-(len(N_)-1)/2)*.62,0,0),0,e)
area((-3,-4,4),(0,0,1.4),1.5,260,(1,.94,.86)); area((4,-3,2),(0,0,1.3),2.5,60,(.8,.88,1)); area((1,3,3),(0,0,1.4),1.2,110)
w=len(N_)*.62; cam((0,-9,1.6),(0,0,1.42),36*9/(w*1.02)); shot(f'{S}/blend/{out}.jpg')
