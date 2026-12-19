"""Narration: records the lines of script.py with ElevenLabs (voice Elizabeth, as in the machine's other films), three takes each, transcribes them and picks one.
   python nar.py gen [ID ...] | pick [ID ...] | show      Takes in ex/voice/ID_N.mp3 (+ .json with the time of every letter); the choice in ex/voice/best.json"""
import json,subprocess,base64,sys,re,os,difflib,concurrent.futures as cf
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);D=H+'/voice';VO='AXdMgz6evoL7OPd7eU12';TAKES=3
from script import LINES
L={l[0]:(l[1],l[2] if len(l)>2 else l[1]) for l in LINES}
TAG={
'01a':'[close, conversational, unhurried]','01b':'[lightly]','01c':'[dry, matter-of-fact]','02a':'[conversational, amused]','02b':'[dry, curious]',
'03a':'[matter-of-fact]','03b':'[warm, clear, conversational]','03c':'[dry, light]','04a':'[cheerful, getting on with it]','04b':'[conversational, clear]','04c':'[plain]','04d':'[interested, slowing down]',
'05a':'[conversational, explaining to a friend]','06a':'[conversational, thinking aloud]','06b':'[clear, unhurried]','06c':'[watching, quietly]','06d':'[clear, explaining to a friend]','06e':'[amused, dry]',
'07a':'[conversational, clear]','07b':'[clear, explaining to a friend, unhurried]','07c':'[plain, matter-of-fact]','07d':'[clear, conversational]','07e':'[interested, building a little]','07f':'[pleased, brisk]',
'08a':'[conversational, dry]','08b':'[clear, curious]','08c':'[conversational, amused]','08c2':'[clear, explaining to a friend]','08c3':'[amused, dry]','08d':'[plain, dry]','09a':'[puzzled, conversational]','09b':'[conversational, dry, unhurried]',
'10a':'[a little conspiratorial, unhurried]','10b':'[deadpan, reading it out]','10c':'[clear, conversational]','10d':'[amused, reading through them]','10e':'[thoughtful, conversational]',
'11a':'[conversational]','11b':'[deadpan, reading it out]','11c':'[quiet, dry]','11d':'[clear, matter-of-fact]','11e':'[thoughtful, plain]','12a':'[conversational, clear]','12b':'[lightly, enjoying the numbers]','12c':'[quieter, honest]',
'13a':'[quiet, dry]','13b':'[deadpan, reading it out]','13c':'[very dry, quiet]'}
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
