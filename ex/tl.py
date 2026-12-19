"""When every word of the narration is spoken.   python tl.py      writes ex/data/tl.json and prints the plan
GAP: silence before a line, in seconds (what is not named: .55). HOLD: silence inside a line, so that there is time to look: line, the word before which it comes, how long (whole beats, tempo.py), where the recording is cut."""
import json,os,re,subprocess
H=os.path.dirname(os.path.abspath(__file__));V=H+'/voice';FPS=24
from script import LINES
GAP={'01a':3.6,'01b':2.0,'01c':1.1,'02a':1.0,'02b':.9,'03a':1.6,'03b':5.2,'03c':.7,
 '04a':3.6,'04b':1.5,'04c':.7,'04d':.8,'05a':1.0,'06a':1.2,'06b':.6,'06c':.7,'06d':.7,'06e':.8,
 '07a':1.1,'07b':.6,'07c':.6,'07d':.7,'07e':.7,'07f':1.1,'08a':2.6,'08b':.7,'08c':.8,'08c2':.8,'08c3':.6,'08d':1.2,
 '09a':1.4,'09b':.6,'10a':1.4,'10b':.8,'10c':.9,'10d':1.0,'10e':1.2,'11a':1.4,'11b':1.6,'11c':.8,'11d':.7,'11e':.8,
 '12a':1.2,'12b':1.0,'12c':2.6,'13a':3.0,'13b':1.4,'13c':1.2}
HOLD={'06b':("I've",6.25,8.46),'06d':('and',1.25,4.20)}
TAIL=22.625
FIRST={'10b_22':.08,'11b_20':.05,'04d_2':.07,'05a_10':.03,'06c_20':.01,'07b_20':.03}     # where the first word is really heard, where the recording's own list of times is wrong
def words(k,n):
    d=json.load(open(f'{V}/{k}_{n}.json'));c=d['characters'];a=d['character_start_times_seconds'];b=d['character_end_times_seconds'];i=0
    if c[0]=='[':i=c.index(']')+1
    W=[];cur=None
    for j in range(i,len(c)):
        if c[j].isspace():cur=None;continue
        if c[j]=='[':                      # a tag in the middle of the line
            cur='skip'
        if cur=='skip':
            if c[j]==']':cur=None
            continue
        if cur is None:cur=[c[j],a[j],b[j]];W.append(cur)
        else:cur[0]+=c[j];cur[2]=b[j]
    if f'{k}_{n}' in FIRST:W[0][1]=FIRST[f'{k}_{n}']
    return W
def plan():
    best=json.load(open(V+'/best.json'));t=0.;L=[]
    for l in LINES:
        k=l[0];n=best[k];W=words(k,n);s,e=W[0][1],W[-1][2];t+=GAP.get(k,.55);off=s
        o=dict(id=k,text=l[1],take=n,off=round(s,3),t0=round(t,3))
        if k in HOLD:
            x,d,c=HOLD[k];i=[re.sub(r'[^a-z\']','',w[0].lower()) for w in W].index(x.lower());W=W[:i]+[[w,a+d,b+d] for w,a,b in W[i:]];e+=d;o['hold']=[c,d]
        L.append(dict(o,t1=round(t+e-s,3),words=[[w,round(t+a-s,3),round(t+b-s,3)] for w,a,b in W]));t+=e-s
    return dict(lines=L,dur=round(t+TAIL,3))
if __name__=='__main__':
    P=plan();json.dump(P,open(H+'/data/tl.json','w'),ensure_ascii=False)
    for l in P['lines']:print(l['id'].ljust(5),f"{int(l['t0']//60)}:{l['t0']%60:05.2f}",f"{l['t1']-l['t0']:5.2f}",' '.join(f"{w}@{a:.1f}" for w,a,b in l['words']))
    print('film',int(P['dur']//60),round(P['dur']%60,1),'pictures',round(P['dur']*FPS))
