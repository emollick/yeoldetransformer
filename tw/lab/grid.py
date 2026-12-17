# the pictures of one run in a grid: grid.py prefix out columns perpage [scale]
import glob,re,sys
from PIL import Image
pre,out,c,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);sc=float(sys.argv[5]) if len(sys.argv)>5 else 1
f=sorted([x for x in glob.glob('/home/user/tw/shots/d/'+pre+'*.png')],key=lambda x:int(re.findall(r'(\d*)\.png',x)[0] or 1))
for k in range(0,len(f),n):
    im=[Image.open(x).convert('RGB') for x in f[k:k+n]];im=[i.resize((round(i.width*sc),round(i.height*sc)),Image.LANCZOS) if sc!=1 else i for i in im]
    w,h=im[0].size;r=-(-len(im)//c);s=Image.new('RGB',(w*c+8*(c-1),h*r+8*(r-1)),(90,90,90))
    for i,x in enumerate(im): s.paste(x,((i%c)*(w+8),(i//c)*(h+8)))
    o=f'/home/user/tw/shots/d/{out}{k//n}.png';s.save(o);print(o,s.size)
