import json,re,sys
sys.path.insert(0,'/home/user/w/v')
best=json.load(open('/home/user/w/v/best.json'));F=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/user/w/am/film.json'))
CUT={'g1a':('g1',0,4.85),'g1b':('g1',5.35,99)}
def words(k):
    d=json.load(open(f'/home/user/w/v/n_{k}_{best[k]}.json'));cs,a,b=d['characters'],d['character_start_times_seconds'],d['character_end_times_seconds'];out=[];w='';t0=None;br=0
    for c,s,e in zip(cs,a,b):
        if c=='[':br=1;continue
        if c==']':br=0;continue
        if br:continue
        if c.isspace():
            if w:out.append((w,t0,te));w='';t0=None
            continue
        if t0 is None:t0=s
        w+=c;te=e
    if w:out.append((w,t0,te))
    return out
cues=[]
for g,at in F['nar']:
    src,a,b=CUT.get(g,(g,0,99));ws=[(w,s-a+at,e-a+at) for w,s,e in words(src) if a<=s+.01 and s<b-.02]
    cur=[]
    def flush():
        global cur
        if cur:cues.append([' '.join(w for w,_,_ in cur),cur[0][1],cur[-1][2]]);cur=[]
    for i,(w,s,e) in enumerate(ws):
        cur.append((w,s,e));txt=' '.join(x for x,_,_ in cur);nx=ws[i+1] if i+1<len(ws) else None
        gap=(nx[1]-e) if nx else 9
        if nx is None or (re.search(r'[.?!]["”]?$',w) and (len(txt)>24 or gap>.8)) or (len(txt)>58 and re.search(r'[,.…]$',w)) or len(txt)>76:flush()
    flush()
def wrap(t):
    if len(t)<=44:return t
    ws=t.split();best=None
    for i in range(1,len(ws)):
        a,b=' '.join(ws[:i]),' '.join(ws[i:]);d=abs(len(a)-len(b))
        if best is None or d<best[0]:best=(d,a+'\n'+b)
    return best[1]
fm=lambda t:'%02d:%02d:%02d,%03d'%(t//3600,t%3600//60,t%60,round((t%1)*1000)%1000)
for i,c in enumerate(cues):
    nx=cues[i+1][1] if i+1<len(cues) else 1e9;c[2]=min(max(c[2]+.35,c[1]+1.1),nx-.04)
out=''
for i,(t,a,b) in enumerate(cues,1):out+=f'{i}\n{fm(a)} --> {fm(b)}\n{wrap(t)}\n\n'
open(sys.argv[2] if len(sys.argv)>2 else '/home/user/w/v/film.srt','w').write(out);print(out)
