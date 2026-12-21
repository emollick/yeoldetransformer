"verbatim check of takes by a hearing model: verb.py ID_N ...  (default: the chosen ones)"
import sys,json,re,concurrent.futures as cf
sys.path[:0]=['/home/user/x','/home/user/w/ex/snd','/home/user/w/ex']
from hear import ask
B=json.load(open('/home/user/w/ex/voice/best.json'));T=json.load(open('/home/user/w/ex/data/tl.json'))['lines'];TX={l['id']:l['text'] for l in T}
L=sys.argv[1:] or [f"{l['id']}_{B[l['id']]}" for l in T]
def one(z):
    k=z.rsplit('_',1)[0];q=f'''This is one take of a narration. The script says: "{TX[k]}"
Listen as a dialogue editor. Report everything that is audible and is NOT in the script or is said differently: throat clearing, coughs, hums, "uh"/"um", audible breaths that stand out, laughs, a word or syllable said twice, a word left out or changed, a word pronounced wrongly, a glitch or click, a strange stress that changes the meaning, an unnatural long vowel. Give the second. If the take is clean, return an empty list. Do not guess: only what you really hear. JSON: {{"found":[{{"at":0.3,"what":"...","bad":2}}],"starts_with":"the first sound you hear, a word or a noise","reads_naturally":8}} (bad: 1 = nobody will notice, 2 = a careful listener notices, 3 = must be cut or recorded again)'''
    t,c=ask(q,[f'/home/user/w/ex/voice/{z}.mp3'],'google/gemini-4-carbon',4000,True);return z,t,c
tot=0
with cf.ThreadPoolExecutor(8) as P:
    for z,t,c in P.map(one,L):
        tot+=c or 0
        try:j=json.loads(t[t.index('{'):t.rindex('}')+1]);print(z,'starts:',j['starts_with'],'| natural',j['reads_naturally'],'|','; '.join(f"{f['at']}s [{f['bad']}] {f['what']}" for f in j['found']) or 'clean')
        except Exception as e:print(z,repr(e),t[:300])
print('total',round(tot,3))
