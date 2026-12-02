import sys,glob,re
from PIL import Image
fs=sorted(glob.glob(sys.argv[1]+'/*.png'));out=sys.argv[2];cols=int(sys.argv[3]);w=int(sys.argv[4]);a=int(sys.argv[5]) if len(sys.argv)>5 else 0;b=int(sys.argv[6]) if len(sys.argv)>6 else 999
fs=fs[a:b];ims=[Image.open(f).convert('RGB') for f in fs];ims=[i.resize((w,int(i.height*w/i.width)),Image.LANCZOS) for i in ims];h=ims[0].height
sh=Image.new('RGB',(cols*w,((len(ims)+cols-1)//cols)*h))
for k,i in enumerate(ims):sh.paste(i,((k%cols)*w,(k//cols)*h))
sh.save(out,quality=92)
