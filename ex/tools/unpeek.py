"writes the pictures of a peek film (peek.py) back into the folders comp.py reads: unpeek.py FILM FR [--res 960x540 --spp 24] ; only every second picture of a shot (those that were rendered), only where the film shows that shot"
import sys,os,cv2,json,argparse
sys.path.insert(0,'/home/user/w/ex');from shotlib import Shots
A=argparse.ArgumentParser();A.add_argument('film');A.add_argument('fr');A.add_argument('--t0',type=float,default=0);A.add_argument('--t1',type=float,default=1e9);A.add_argument('--shots',default='');A.add_argument('--skip',default='01b,01c');A.add_argument('--step',type=int,default=2);a=A.parse_args()
S=Shots();c=cv2.VideoCapture(a.film);n=int(c.get(7));k=0;L=[q for q in S.L if (q['id'] in a.shots.split(',') if a.shots else q['t1']>a.t0 and q['t0']<a.t1)];w=0
for q in L:
    m=max(1,round((q['t1']-q['t0'])*24));d=os.path.join(a.fr,S.folder(q,'960x540',24,1));os.makedirs(d,exist_ok=True)
    for i in range(m):
        ok,x=c.read();k+=1
        if not ok:break
        if i%a.step or q['id'] in a.skip.split(','):continue
        cv2.imwrite(os.path.join(d,f'{i:05d}.jpg'),x,[1,95]);w+=1
    if not ok:break
print(k,'of',n,'read,',w,'written');S.K.p.kill()
