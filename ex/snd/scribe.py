"""What a listener writes down: the finished mix goes to ElevenLabs' speech to text (a few cents, ten seconds), then every word is compared with the script and with the times the pictures were made for.
   ffmpeg -i MIX.wav -ac 1 -b:a 80k MIX.mp3;  python scribe.py MIX.mp3 WORDS.json      (WORDS.json is kept; the second time nothing is sent)
Good result: only numbers are written differently (56 for fifty-six), and the median of the differences in time is under .02 s."""
import sys,json,subprocess,re,difflib,os,statistics as st
f,o=sys.argv[1:3];H=os.path.dirname(os.path.abspath(__file__))
if not os.path.exists(o):
    r=subprocess.run(['curl','-s','-m','280','https://api.elevenlabs.io/v1/speech-to-text','-H','xi-api-key: '+os.environ.get('ELEVENLABS_API_KEY','x'),'-F','model_id=scribe_v1','-F','language_code=en','-F','tag_audio_events=false','-F','timestamps_granularity=word','-F','file=@'+f],capture_output=True,text=True).stdout
    try:json.loads(r)['words']
    except Exception:print(r[:600]);sys.exit(1)
    open(o,'w').write(r)
def norm(s):return re.findall(r"[a-z0-9']+",s.lower().replace('’',"'").replace('g.p.t.','gpt').replace('l.l.m','llm').replace('-',' '))
A=[(x,l['id'],a) for l in json.load(open(os.path.join(H,'..','data','tl.json')))['lines'] for w,a,b in l['words'] for x in norm(w)]
B=[(x,w['start']) for w in json.load(open(o))['words'] if w['type']=='word' for x in norm(w['text'])]
D=[];n=0
for t,a,b,c,d in difflib.SequenceMatcher(None,[x[0] for x in A],[x[0] for x in B],autojunk=False).get_opcodes():
    if t=='equal':D+=[(B[c+i][1]-A[a+i][2],*A[a+i]) for i in range(b-a)]
    else:n+=1;print(f"{A[min(a,len(A)-1)][1]} {B[min(c,len(B)-1)][1]:7.2f}  script: {' '.join(x[0] for x in A[max(0,a-2):b+2])!r:50}  heard: {' '.join(x[0] for x in B[max(0,c-2):d+2])!r}")
print(len(A),'words in the script,',len(B),'heard,',n,'places differ; time of the words against the plan: median',round(st.median(x[0] for x in D),3),'s, middle half',[round(q,3) for q in st.quantiles([x[0] for x in D],n=4)][::2])
for d,w,i,t in sorted(D,key=lambda x:-abs(x[0]))[:12]:
    if abs(d)>.4:print('  ',i,w,'planned',round(t,2),'heard',round(d,2),'s later' if d>0 else 's earlier (often only a pause before it)')
