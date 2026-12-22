import sys; from PIL import Image
I=[Image.open(f).convert('RGB') for f in sys.argv[3:]]; c=int(sys.argv[2]); w=1500//c; h=int(w*I[0].height/I[0].width); s=Image.new('RGB',(w*c,h*-(-len(I)//c))); [s.paste(i.resize((w,h)),((j%c)*w,(j//c)*h)) for j,i in enumerate(I)]; s.save(sys.argv[1])
