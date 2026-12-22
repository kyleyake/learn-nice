import bpy,sys
for f in sys.argv[sys.argv.index('--')+1:]:
    with bpy.data.libraries.load(f) as (a,b): print('LS',f.split('/')[-1],len(a.objects),a.objects[:70])
