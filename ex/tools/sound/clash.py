"""which notes a half tone (or a flat ninth) apart sound together, how long, how loud"""
import json,sys
sys.path.insert(0,'/home/user/w/ex/snd');import score
NM=['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B'];nm=lambda m:NM[m%12]+str(m//12-1)
RINGD=dict(harp=1.3,vib=1.6,up=1.,bell=1.,glass=1.)
D=sys.argv[1]
for k in (sys.argv[2].split(',') if len(sys.argv)>2 else score.CUES):
    b0=score.CUES[k][0];t00,L=json.load(open(f'{D}/{k}.json'));b0=t00/.625;R=[]
    H=[(q[0],q[1],q[1]+(max(q[3],RINGD.get(q[0],0)) if q[0] in RINGD and (len(q)<6 or q[5]<0) else q[3]+.5*max(0,q[5] if len(q)>5 else 0)),q[2],q[4]) for q in L if q[0] not in('mar','xyl','cym','timp','timpR')]
    for a in range(len(H)):
        for b in range(a+1,len(H)):
            x,y=H[a],H[b];iv=abs(x[3]-y[3])
            if iv%12 not in(1,) and iv!=11:continue
            if iv>13:continue
            o=min(x[2],y[2])-max(x[1],y[1])
            if o>.28 and min(x[4],y[4])>.1:R.append((o*min(x[4],y[4])**.5,max(x[1],y[1])/.625+b0,o/.625,x[0],nm(x[3]),y[0],nm(y[3]),x[4],y[4]))
    R.sort(reverse=True);print('==',k,len(R));seen=set();n=0
    for r in R:
        q=(round(r[1]/2),r[4],r[6])
        if q in seen:continue
        seen.add(q);n+=1;print(f'   beat {r[1]:7.2f} for {r[2]:4.1f}: {r[3]} {r[4]} against {r[5]} {r[6]}   ({r[7]:.2f},{r[8]:.2f})')
        if n>=9:break
