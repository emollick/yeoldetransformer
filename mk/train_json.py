# train_json.py : the page's training record (am/web/data/train.json) from the re-run's snapshots (train_snap.npz) and answers (train_say.npz)
import json,sys,numpy as np
H='/home/user/w/'
Z=np.load(H+'mk/train_snap.npz');Y=np.load(H+'mk/train_say.npz')
words=['IS','THE','?','GREAT','QUESTION','!','.','NOT','PERHAPS','TEA','CAT','MOON','TRAIN','QUEEN','CHEESE','GHOST','EGG','HOT','LATE','ASLEEP','ROUND','REAL','HUNGRY','MINE']
say,ok=Y['say'],Y['ok'];dot=words.index('.')
def letters(t):
    t=list(t);t=t[:t.index(dot)+1] if dot in t else t
    return ''.join(chr(97+int(x)) for x in t)
ans=[];ix={};ch=[]
for i in range(say.shape[1]):
    c=[];pr=None
    for s in range(say.shape[0]):
        a=letters(say[s,i])
        if a not in ix:ix[a]=len(ans);ans.append(a)
        if ix[a]!=pr:c+=[s,ix[a]];pr=ix[a]
    ch.append(c)
gq=[int(sum(letters(say[s,i]).startswith('def') for i in range(say.shape[1]))) for s in range(say.shape[0])]
out=dict(note='The real training of this machine: %d snapshots. ans: answers as letters, one per word, in the order of the 24 words. ch: for each of the 56 questions, pairs of snapshot and answer.'%len(Z['step']),
 words=words,steps=[int(x) for x in Z['step']],loss=[round(float(x),4) for x in Z['loss']],ok=[int(x) for x in ok.sum(1)],gq=gq,phase=[int(x) for x in Z['phase']],
 q=[str(x) for x in Y['q']],a=[str(x) for x in Y['a']],ans=ans,ch=ch)
f=sys.argv[1] if len(sys.argv)>1 else H+'am/web/data/train.json'
json.dump(out,open(f,'w'),separators=(',',':'))
