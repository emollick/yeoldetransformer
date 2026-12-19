"""Contact sheets of test pictures with what is being said under them.   python sheet.py DIR OUTPREFIX [--w 320] [--cols 2] [--rows 8] [--shots A,B,C*]"""
import os,sys,json,argparse
from PIL import Image,ImageDraw,ImageFont
H=os.path.dirname(os.path.abspath(__file__));A=argparse.ArgumentParser();A.add_argument('dir');A.add_argument('out');A.add_argument('--w',type=int,default=320);A.add_argument('--cols',type=int,default=2);A.add_argument('--rows',type=int,default=8);A.add_argument('--shots',default='');A.add_argument('--n',type=int,default=3);a=A.parse_args()
F=json.load(open(H+'/film.json'));TL=json.load(open(H+'/data/tl.json'));W=[w for l in TL['lines'] for w in l['words']];f=ImageFont.truetype(H+'/fonts/Inter-Regular.otf',15);L={}
for n in sorted(os.listdir(a.dir)):
    if n.endswith('.jpg') and '_' in n and not n.endswith('.t.jpg'):s,t=n[:-4].rsplit('_',1);L.setdefault(s,[]).append((float(t),n))
S=[s for s in F['shots'] if s['id'] in L]
if a.shots:Q=a.shots.split(',');S=[s for s in S if s['id'] in Q or any(q.endswith('*') and s['id'].startswith(q[:-1]) for q in Q)]
w=a.w;h=w*9//16;cw=w*a.n+4*(a.n-1)+16;rh=h+44;per=a.cols*a.rows
for k in range(0,len(S),per):
    G=S[k:k+per];rows=-(-len(G)//a.cols);im=Image.new('RGB',(cw*a.cols,rh*rows),(24,24,26));d=ImageDraw.Draw(im)
    for i,s in enumerate(G):
        x=(i%a.cols)*cw;y=(i//a.cols)*rh
        for j,(t,n) in enumerate(L[s['id']][:a.n]):im.paste(Image.open(a.dir+'/'+n).convert('RGB').resize((w,h),Image.LANCZOS),(x+j*(w+4),y))
        tx=' '.join(q[0] for q in W if s['t0']-.1<=(q[1]+q[2])/2<s['t1']);d.text((x+2,y+h+3),f"{s['id']}  {int(s['t0']//60)}:{s['t0']%60:04.1f} +{s['t1']-s['t0']:.1f}  {tx}"[:int(cw/7.4)],font=f,fill=(230,228,220))
        r=f"{tx}"[int(cw/7.4)-22:int(cw/7.4)*2-30]
        if r:d.text((x+2,y+h+21),r,font=f,fill=(180,178,170))
    im.save(f'{a.out}{k//per:02d}.jpg',quality=90);print(f'{a.out}{k//per:02d}.jpg',im.size,G[0]['id'],G[-1]['id'])
