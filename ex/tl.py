"""When every word of the narration is spoken.   python tl.py      writes ex/data/tl.json and prints the plan
GAP: silence before a line, in seconds (what is not named: .55). HOLD: silence inside a line, so that there is time to look: {line: [(the word before which it comes, the how manieth of that name, how long: whole beats, tempo.py), ...]}."""
import json,os,re,subprocess,array
H=os.path.dirname(os.path.abspath(__file__));V=H+'/voice';FPS=24
from script import LINES
GAP={'01a':2.6,'01b':1.9,'01c':.88,'02a':1.1,'02b':1.0,'03a':1.0,'03b':.8,'03c':.7,'03d':.8,'04a':.9,'04b':.8,'05a':1.0,'05b':.7,'05c':.9,
 '06a':1.7,'06b':1.0,'06c':.9,'07a':1.0,'07b':.82,'07c':1.1,'07d':.7,'08a':.82,'08b':.7,'08d':.9,'08e':1.0,'08f':1.2,'09a':1.1,'09b':.6,
 '10a':1.5,'10b':.9,'10c':.9,'10d':1.1,'10e':.9,'10f':.9,'11a':1.4,'11b':1.0,'11c':.8,'11d':.8,'11e':.8,'11h':.9,
 '12a':1.3,'12b':3.323,'13a':2.435,'13b':1.2}
HOLD={'02a':[('except',1,2.5)],'07b':[('the',3,.75),('the',8,1.5)],'07c':[("that's",1,1.25)],'08a':[('for',1,1.)],'08d':[('cheese',1,1.5)],'12a':[('with',1,1.25)]}
TAIL=22.625
FIRST={'12a_0':.03}     # where the first word is really heard, where the recording's own list of times is wrong
CUT={'04a_0':.72,'07b_1':.99,'08d_0':.94}      # takes that begin with a cleared throat: heard only from this second on
LATE={'07b_1':1.03}      # the first word comes later than the list of times says (only the word moves, the line stays where it is)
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
def silent(k,n,t):
    "the middle of the longest quiet stretch in the recording just before the time t"
    x=array.array('h',subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f'{V}/{k}_{n}.mp3','-f','s16le','-ac','1','-ar','16000','-'],capture_output=True,check=True).stdout);h=160;top=max(abs(v) for v in x);best=(0,0,0);r=None
    for i in range(int((t-.9)*100),int((t+.12)*100)):
        q=max(abs(v) for v in x[i*h:(i+1)*h])<.02*top
        if q and r is None:r=i
        if r is not None and(not q or i==int((t+.12)*100)-1):best=max(best,(i-r,r,i));r=None
    assert best[0]>=8,(k,t,best)
    return (best[1]+best[2])/200
def plan():
    best=json.load(open(V+'/best.json'));t=0.;L=[]
    for l in LINES:
        k=l[0];n=best[k];W=words(k,n);s,e=W[0][1],W[-1][2];t+=GAP.get(k,.55);off=s
        o=dict(id=k,text=l[1],take=n,off=round(s,3),t0=round(t,3))
        if k in HOLD:
            o['hold']=[]
            for x,q,d in HOLD[k]:
                N=[re.sub(r'[^a-z\']','',w[0].lower()) for w in W];i=[j for j,v in enumerate(N) if v==x][q-1];c=silent(k,n,W[i][1]-sum(h[1] for h in o['hold']));W=W[:i]+[[w,a+d,b+d] for w,a,b in W[i:]];e+=d;o['hold'].append([round(c,3),d])   # c: where the recording is cut (its own time)
        if f'{k}_{n}' in CUT:o['cut']=CUT[f'{k}_{n}']
        if f'{k}_{n}' in LATE:W[0][1]=LATE[f'{k}_{n}']
        L.append(dict(o,t1=round(t+e-s,3),words=[[w,round(t+a-s,3),round(t+b-s,3)] for w,a,b in W]));t+=e-s
    return dict(lines=L,dur=round(t+TAIL,3))
if __name__=='__main__':
    P=plan();json.dump(P,open(H+'/data/tl.json','w'),ensure_ascii=False)
    for l in P['lines']:print(l['id'].ljust(5),f"{int(l['t0']//60)}:{l['t0']%60:05.2f}",f"{l['t1']-l['t0']:5.2f}",' '.join(f"{w}@{a:.1f}" for w,a,b in l['words']))
    print('film',int(P['dur']//60),round(P['dur']%60,1),'pictures',round(P['dur']*FPS))
