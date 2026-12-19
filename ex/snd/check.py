"""Goes over the bank once more: a note may hold only one note. Cuts a recording where the next note of the scale begins, throws out what is too short, too weak or noisy.   python check.py BANKDIR"""
import sys,os,numpy as np
from bank import SR
D=sys.argv[1];SUS=('vlnA','vlaA','celA','basA','clar','afl','bsn','horn')
def track(x,m,w=.18,hop=.06):
    "how strongly the tone m is heard against its neighbours, along the recording"
    n=int(w*SR);H=int(hop*SR);o=[];N=2*SR;df=SR/N;win=np.hanning(n)
    for i in range(0,max(1,len(x)-n),H):
        s=x[i:i+n];s=s*win[:len(s)];P=np.abs(np.fft.rfft(s,N));R=[]
        for d in(-2,-1,0,1,2,-3,3):
            f0=440*2**((m+d-69)/12);v=0
            for h,wt in((1,1.),(2,.8),(3,.6),(4,.4)):
                a,b=int(f0*h*2**(-.4/12)/df),int(f0*h*2**(.4/12)/df)+1
                if b<len(P):v+=wt*P[a:max(b,a+1)].max()
            R.append((v,d))
        R.sort(reverse=True);o.append((i,R[0][1],R[0][0]/(R[1][0]+1e-9),float(np.sqrt(np.mean(x[i:i+n]**2)))))
    return o
for f in sorted(os.listdir(D)):
    k=f[:-4]
    if not f.endswith('.npz') or (len(sys.argv)>2 and k not in sys.argv[2:]) or k in('harp','up','glass'):continue
    z=np.load(f'{D}/{f}');out={};drop=[];cutn=0;sus=k in SUS;L=[]
    for q in z.files:
        if q.endswith('_c'):continue
        x=z[q];c=float(z[q+'_c']);m=int(q.split('_')[0])+c;T=track(x,m);top=max(e[3] for e in T);end=len(x);i0=0;ok=[e for e in T if e[3]>top*.12]
        if not ok:drop.append(q);continue
        # the first place from which another tone rules for two windows on end
        for a,b in zip(T,T[1:]+[T[-1]]):
            if a[0]>.10*SR and a[1]!=0 and b[1]!=0 and a[3]>top*.10 and abs(a[1])<=3 and a[2]>1.25:end=a[0]+int(.02*SR);cutn+=1;break
        first=[e for e in T if e[0]<end and e[1]==0]
        if len(first)<(5 if sus else 2):drop.append(q);continue
        y=x[:end].copy();fd=min(len(y)//4,int(.06*SR));y[-fd:]*=np.linspace(1,0,fd)
        on=np.argmax(np.abs(y)>.12*np.abs(y).max());y=y[max(0,on-int((.03 if sus else .006)*SR)):]
        if len(y)<(.9 if sus else .12)*SR:drop.append(q);continue
        nz=np.sqrt(np.mean(y[-SR//20:]**2))/(np.abs(y).max()+1e-9);L.append(len(y)/SR);out[q]=y.astype(np.float32);out[q+'_c']=np.float32(c)
    np.savez(f'{D}/../bank2/{k}.npz',**out);N=[int(q.split('_')[0]) for q in out if not q.endswith('_c')]
    print(k,len(N),'kept,',len(drop),'dropped,',cutn,'cut; length',round(min(L),2),round(float(np.median(L)),2),round(max(L),2),'| missing',[m for m in range(min(N),max(N)+1) if m not in N],flush=True)
