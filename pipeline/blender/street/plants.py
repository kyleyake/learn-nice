import sys; sys.path.insert(0,'/private/tmp/claude-502/s/977834780994/scratchpad/blend'); from common import *
k=sys.argv[-1]; fresh(800,800,16); t=open(S+'/lab/sober/plants_lib.py').read(); exec(t); 
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
{'palm':palm,'brush':brush,'sponge':sponge,'tissue':tissue,'hedge':scourer}[k](); bpy.ops.wm.save_as_mainfile(filepath=S+f'/lab/street/parts/{k}.blend'); print('SHOT saved',k)
