import sys,glob,json,re
from PIL import Image,ImageDraw
d,sd=sys.argv[1],sys.argv[2];a=0;ids=[]
for s in json.load(open(sd)):
    n=round(s['dur']*24);ids.append((a,a+n,s['id']));a+=n
fs=sorted(glob.glob(d+'/f*.png'));ims=[]
for f in fs:
    fr=int(re.search(r'f(\d+)',f).group(1));im=Image.open(f).convert('RGB');w=480;im=im.resize((w,int(im.height*w/im.width)));dr=ImageDraw.Draw(im);nm=[i for x,y,i in ids if x<=fr<y];dr.rectangle((0,0,90,14),fill=(0,0,0));dr.text((3,2),f"{nm[0] if nm else ''} {fr}",fill=(255,255,255));ims.append(im)
part=int(sys.argv[3]) if len(sys.argv)>3 else 0;cols=3;per=24
sub=ims[part*per:(part+1)*per];h=sub[0].height;sh=Image.new('RGB',(cols*480,((len(sub)+cols-1)//cols)*h))
for i,im in enumerate(sub):sh.paste(im,((i%cols)*480,(i//cols)*h))
sh.save(f'prev/sheet{part}.png')
