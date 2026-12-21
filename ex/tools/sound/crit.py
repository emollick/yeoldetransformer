"a hearing model as music editor: crit.py MIX.wav [part ...]"
import sys,json,subprocess,concurrent.futures as cf
sys.path[:0]=['/home/user/x','/home/user/w/ex/snd','/home/user/w/ex'];import ev
from hear import ask
W=sys.argv[1];PARTS=[(0,104,'opening: a photograph, a chatbot answers, the title, three words, the sentence is cut into tokens'),(103,202,'embedding, weight: a pulley on a lever'),(201,320,'the question goes into the machine, it begins to answer, first stage: it looks back'),(319,446,'second stage: scores; third stage: it picks one; the photograph; temperature'),(445,558,'training: from random to all right'),(557,697,'making things up; how big; a climb over an endless field of machines (from 5 to 90 s after 625 s); morning')]
want=[int(x) for x in sys.argv[2:]] or range(len(PARTS));names={'01':'photo','02':'large language model','03':'token','04':'embedding','05':'weight','06':'answer','07':'look back','08':'score','09':'temperature','10':'training','11':'made-up answers','12':'size','13':'morning'}
def one(i):
    a,b,x=PARTS[i];f=f'v3/snd/c_{i}.mp3';subprocess.run(['ffmpeg','-v','error','-y','-ss',str(a),'-t',str(b-a),'-i',W,'-b:a','160k',f])
    L='\n'.join(f"{l['t0']-a:.0f} s: {' '.join(w[0] for w in l['words'])}" for l in ev.TL['lines'] if a<=l['t0']<b)
    q=f'''This is part {i+1} of 6 of the sound track of a calm, realistic, slightly witty explainer film: at night in an empty gallery a narrator explains a large brass machine, a language model built from gears, pulleys and string. The score is for harp, solo strings, clarinet, vibraphone, piano, bells; every word of the machine has its own note. Machine sounds are heard as well. This part: {x}. What is said, with the second at which each line begins:
{L}
Listen as an experienced film sound mixer and music editor. List only what you really hear and would change before release, each with the second (mm:ss from the start of this recording), what it is, and how bad it is (1 = a detail, 3 = has to be changed). Look for: a word that is hard to understand because something covers it; music that is too busy or too loud under the voice; notes that sound wrong together; instruments that sound synthetic; joins that are abrupt or places where the music just stops; stretches of more than 20 seconds that become monotonous; machine sounds that disturb. Then say in two sentences what works. JSON: {{"changes":[{{"at":"0:12","what":"...","bad":2}}],"works":"...","music_mark":7,"mix_mark":7}}'''
    t,c=ask(q,[f],'google/gemini-4-carbon',6000,True);return i,t,c
tot=0
with cf.ThreadPoolExecutor(4) as P:
    for i,t,c in P.map(one,want):
        tot+=c or 0;print('=== part',i,PARTS[i][2][:60],'cost',c)
        try:
            j=json.loads(t[t.index('{'):t.rindex('}')+1]);a=PARTS[i][0]
            for z in sorted(j['changes'],key=lambda z:z['at']):m,s=z['at'].split(':')[-2:];T=a+int(m)*60+float(s);sh=next((q['id'] for q in ev.FILM if q['t0']<=T<q['t1']),'?');print(f"  {T:6.1f} {sh:4s} [{z['bad']}] {z['what']}")
            print('  works:',j['works'],'| music',j['music_mark'],'mix',j['mix_mark'])
        except Exception as e:print(repr(e),t[:1500])
print('total',round(tot,3))
