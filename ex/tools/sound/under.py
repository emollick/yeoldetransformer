"where the voice does not stand clear of the rest: stretches in which nar - rest < LIM dB while a word is being spoken.  python under.py STEMSDIR [LIM]"
import sys,json,numpy as np,soundfile as sf
sys.path.insert(0,'/home/user/w/ex/snd');import loud,ev
D=sys.argv[1];LIM=float(sys.argv[2]) if len(sys.argv)>2 else 6.
C={k:loud.curve(sf.read(f'{D}/{k}.wav',dtype='float32')[0],.3,.05) for k in('nar','mus','sfx','amb')};n=min(map(len,C.values()));P=lambda k:10**(C[k][:n]/10)
rest=10*np.log10(P('mus')+P('sfx')+P('amb'));W=[(b,e,x) for l in ev.TL['lines'] for x,b,e in l['words']]
t=np.arange(n)*.05+.15
sp=np.zeros(n,bool)
for b,e,x in W:sp|=(t>b+.05)&(t<e-.03)
d=C['nar'][:n]-rest;bad=sp&(d<LIM)
i=0;R=[]
while i<n:
    if bad[i]:
        j=i
        while j<n and (bad[j] or bad[min(n-1,j+1)] or bad[min(n-1,j+2)] or bad[min(n-1,j+3)]):j+=1
        if (j-i)*.05>=.15 and np.median(C["nar"][i:j])>-25:R.append((t[i],t[j-1],float(np.median(d[i:j])),float(d[i:j].min()),{k:float(np.median(C[k][i:j])) for k in C}))
        i=j
    i+=1
q=lambda s:next((z['id'] for z in ev.FILM if z['t0']<=s<z['t1']),'?')
for a,b,m,mi,c in R:
    ws=' '.join(x for s,e,x in W if s<b and e>a);print(f"{q(a):4s} {a:7.2f}-{b:7.2f} {m:5.1f} min {mi:5.1f}  nar {c['nar']:5.1f} mus {c['mus']:5.1f} sfx {c['sfx']:6.1f} amb {c['amb']:6.1f}  {ws[:80]}")
print(len(R),'stretches,',round(sum(b-a for a,b,*_ in R),1),'s')
