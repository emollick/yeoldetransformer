"""Narration: records the lines of script.py with ElevenLabs (voice Elizabeth, as in the machine's other films), three takes each, transcribes them and picks one.
   python nar.py gen [ID ...] | pick [ID ...] | show      Takes in ex/voice/ID_N.mp3 (+ .json with the time of every letter); the choice in ex/voice/best.json"""
import json,subprocess,base64,sys,re,os,difflib,concurrent.futures as cf
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);D=H+'/voice';VO='AXdMgz6evoL7OPd7eU12';TAKES=3
from script import LINES
L={l[0]:(l[1],l[2] if len(l)>2 else l[1]) for l in LINES}
TAG={                                                                         # never the word "clear" in here: the voice then clears its throat
'01a':'[warm, conversational, close]','01b':'[lightly]','01c':'[interested]','02a':'[conversational, explaining to a friend]','02b':'[plain, conversational]',
'03a':'[friendly, getting on with it]','03b':'[plain, explaining to a friend]','03c':'[lightly]','03d':'[matter-of-fact]','04a':'[plain, explaining to a friend]','04b':'[interested, pointing it out]',
'05a':'[plain, explaining to a friend, unhurried]','05b':'[conversational, plain]','05c':'[conversational, enjoying the numbers]','06a':'[cheerful, getting on with it]','06b':'[watching it, amused]','06c':'[interested, slowing down]',
'07a':'[conversational, plain]','07b':'[plain, watching it, unhurried]','07c':'[plain, explaining to a friend]','07d':'[conversational, amused, dry]','08a':'[conversational, plain]','08b':'[plain, explaining to a friend, unhurried]',
'08c':'[interested, pointing it out]','08d':'[plain, building a little]','08e':'[pleased, brisk]','08f':'[conversational, plain]','09a':'[conversational, dry, unhurried]','09b':'[plain, conversational]',
'10a':'[conversational, amused]','10b':'[plain, explaining to a friend, unhurried]','10c':'[amused, dry]','10d':'[interested, warm]','10e':'[plain, curious]','10f':'[plain, conversational]',
'11a':'[conversational, curious]','11b':'[a little conspiratorial, unhurried]','11c':'[deadpan, reading it out]','11d':'[plain, conversational]','11e':'[thoughtful, plain]','11f':'[conversational]','11g':'[deadpan, reading it out]','11h':'[conversational, friendly]',
'12a':'[lightly, enjoying the numbers]','12b':'[quieter, honest]','13a':'[quiet, dry]','13b':'[deadpan, reading it out]'}
def go(a):
    k,n=a;f=f'{D}/{k}_{n}';err=''
    if os.path.exists(f+'.mp3'):return k,n,'there'
    for tr in range(4):
        r=subprocess.run(['curl','-s','-X','POST','https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_192','-H','xi-api-key: x','-H','content-type: application/json','-d',json.dumps(dict(model_id='eleven_v4',inputs=[dict(text=(TAG.get(k,'')+' '+L[k][1]).strip(),voice_id=VO)],settings=dict(stability=.35)))],capture_output=True,text=True)
        try:
            d=json.loads(r.stdout);open(f+'.mp3','wb').write(base64.b64decode(d['audio_base64']));json.dump(d.get('alignment') or d.get('normalized_alignment'),open(f+'.json','w'));return k,n,'ok'
        except Exception:err=r.stdout[:200]
    return k,n,err
norm=lambda s:re.sub(r'[^a-z0-9 ]','',re.sub(r'\[.*?\]','',s).lower().replace('-',' ').replace('g.p.t.','gpt').replace('l.l.m.','llm')).split()
def ck(a):
    k,n=a;f=f'{D}/{k}_{n}.mp3'
    try:d=json.loads(subprocess.run(['curl','-s','-X','POST','https://api.elevenlabs.io/v1/speech-to-text','-H','xi-api-key: x','-F','model_id=scribe_v3','-F','file=@'+f],capture_output=True,text=True).stdout)
    except Exception as e:return k,n,0,0,str(e)
    a,b=norm(L[k][1]),norm(d.get('text',''));w=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout or 0)
    return k,n,round(difflib.SequenceMatcher(None,a,b).ratio(),3),round(w,2),d.get('text','')
if __name__=='__main__':
    m=sys.argv[1];ks=sys.argv[2:] or list(L);J=[(k,n) for k in ks for n in range(TAKES)]
    if m=='gen':
        with cf.ThreadPoolExecutor(6) as ex:
            bad=[x for x in ex.map(go,J) if x[2] not in('ok','there')]
        print('failed',bad)
    if m=='pick':
        with cf.ThreadPoolExecutor(6) as ex:R=list(ex.map(ck,J))
        json.dump(R,open(D+'/check.json','w'),indent=0)
        for r in R:print(r[:4],'' if r[2]>=.97 else r[4])
