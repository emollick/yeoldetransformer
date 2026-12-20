"""Subtitles with exactly the spoken words.   python srt.py OUT.srt      reads data/tl.json (lines and the time of every word)"""
import sys,json,os,re
TL=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'data/tl.json')));C=[]
def names(W):
    "the narration script spells abbreviations for the voice (G.P.T. three); written they look as everybody knows them (GPT-3)"
    o=[];i=0
    while i<len(W):
        w,a,b=W[i][0],W[i][1],W[i][2];n=W[i+1] if i+1<len(W) else None
        if w=='Chat' and n and n[0].startswith('G.P.T.'):w,b='ChatGPT'+n[0][6:],n[2];i+=1
        elif w=='G.P.T.' and n and n[0].startswith('three'):w,b='GPT-3'+n[0][5:],n[2];i+=1
        elif w.startswith('L.L.M.'):w='LLM'+(w[6:] or ('.' if n is None or n[0][:1].isupper() else ''))
        o.append([w,a,b]);i+=1
    return o
def cost(W):
    s=' '.join(w[0] for w in W);n=len(s);d=W[-1][2]-W[0][1];e=W[-1][0][-1:]
    c=0 if re.search(r'[.!?]["\u201d]?$',W[-1][0]) else 18 if e in',;:' else 60
    c+=5000*any(q[1]-p[2]>.9 for p,q in zip(W,W[1:]))                        # never over a pause
    c+=40*bool(re.fullmatch(r"(a|an|the|of|to|in|on|at|by|from|and|or|but|it|it's|is|are|was|that|which|for|with|as|too|very|so|because|than|can|has|have|this|these|its|their|one|two|three|every|each|not|no|more|how|what|when|if|we|you|i|they)",W[-1][0],re.I))      # nor after a word that belongs to the next one
    return c+(n>84)*4000+max(0,n-70)*1.5+max(0,26-n)*1.2+(d>6.8)*400+max(0,1.1-d)*30+(n/max(d,.3)>21)*25+22
for l in TL['lines']:
    W=names(l['words']);n=len(W);B=[0]+[1e9]*n;P=[0]*(n+1)
    for j in range(1,n+1):
        for i in range(max(0,j-22),j):
            c=B[i]+cost(W[i:j])
            if c<B[j]:B[j]=c;P[j]=i
    o=[];j=n
    while j:o.append(W[P[j]:j]);j=P[j]
    C+=[(w[0][1],w[-1][2],' '.join(x[0] for x in w)) for w in o[::-1]]
def lines(s):
    if len(s)<=42:return s
    k=min((i for i,c in enumerate(s) if c==' '),key=lambda i:abs(i-len(s)/2)*1.+(0 if s[i-1] in',.;:?!' else 7)+(9 if re.search(r'\b(a|an|the|of|to|in|and|it|is|that|for|with|as)$',s[:i],re.I) else 0)+max(0,max(i,len(s)-i-1)-42)*20);return s[:k]+'\n'+s[k+1:]
def ts(t):h=int(t*1000+.5);return f'{h//3600000:02d}:{h//60000%60:02d}:{h//1000%60:02d},{h%1000:03d}'
O=[]
for i,(a,b,s) in enumerate(C):
    e=max(b+.35,a+1.1)
    if i+1<len(C):e=min(e,C[i+1][0]-.06) if C[i+1][0]-b<.9 else e
    O.append(f'{i+1}\n{ts(a-.04)} --> {ts(e)}\n{lines(s)}\n')
open(sys.argv[1],'w',encoding='utf-8').write('\n'.join(O));L=[max(len(q) for q in lines(s).split('\n')) for _,_,s in C];print(len(C),'subtitles, longest line',max(L),'shortest time',round(min(b-a for a,b,_ in C),2),'fastest',round(max(len(s)/(max(b+.35,a+1.1)-a) for a,b,s in C),1),'letters a second')
