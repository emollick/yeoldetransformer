"what is heard in a take before its first word, between its words and after the last: python pre.py [ID_N ...] (default: the chosen takes)"
import sys,json,numpy as np
sys.path[:0]=['/home/user/w/ex/snd','/home/user/w/ex'];import loud,tl,voice
B=json.load(open('/home/user/w/ex/voice/best.json'));L=sys.argv[1:] or [f"{l['id']}_{B[l['id']]}" for l in json.load(open('/home/user/w/ex/data/tl.json'))['lines']]
for z in L:
    k,n=z.rsplit('_',1);x=voice.load(f'/home/user/w/ex/voice/{z}.mp3').astype(np.float64);y=np.stack([x,x],1);g=-17-loud.lufs(y);c=loud.curve(y,.05,.01)+g;W=tl.words(k,n);s=W[0][1];t=np.arange(len(c))*.01+.025
    q=c[t<s-.04];on=t[:len(q)][q>-42] if len(q) else []
    r=[]
    if len(on):
        r.append(f"BEFORE {len(on)*.01:.2f} s over -42, {on[0]:.2f}-{on[-1]:.2f}, loudest {q.max():.1f}")
    for a,b in zip(W,W[1:]):
        if b[1]-a[2]>.22:
            m=(t>a[2]+.09)&(t<b[1]-.06);u=c[m]
            if len(u) and (u>-36).sum()>5:r.append(f"in the gap {a[0]} | {b[0]} at {a[2]:.2f}: {(u>-36).sum()*.01:.2f} s, loudest {u.max():.1f}")
    e=W[-1][2];u=c[t>e+.12]
    if len(u) and (u>-38).sum()>5:r.append(f"AFTER {(u>-38).sum()*.01:.2f} s, loudest {u.max():.1f} (the recording goes on {len(x)/48000-e:.2f} s after the last word)")
    print(z,f'first word at {s:.2f}','; '.join(r) or '-')
