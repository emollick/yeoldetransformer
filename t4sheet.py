import sys,os
from PIL import Image,ImageDraw
D=sys.argv[1];out=sys.argv[2];L=[int(x) for x in sys.argv[3].split(',')];C=int(sys.argv[4]) if len(sys.argv)>4 else 2;w=int(sys.argv[5]) if len(sys.argv)>5 else 960
h=round(w*804/1920);R=(len(L)+C-1)//C;W=Image.new('RGB',(C*w,R*h))
for k,n in enumerate(L):
    p=f'{D}/f{n:05d}.jpg'
    if not os.path.exists(p):continue
    im=Image.open(p).convert('RGB').resize((w,h),Image.LANCZOS);ImageDraw.Draw(im).text((6,4),str(n),fill=(255,255,0));W.paste(im,((k%C)*w,(k//C)*h))
W.save(out,quality=90)
