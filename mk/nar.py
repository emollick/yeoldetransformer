# nar.py : the making-of narration. Reads the lines from script.md, adds the reading directions below, records three takes of each
# with ElevenLabs (voice Elizabeth, as in the film), transcribes every take, keeps the best and writes timing.json for the scenes.
#   /home/user/w/ve/bin/python nar.py gen [N3a N3b ...]     record (3 takes each; skips takes that exist)
#   /home/user/w/ve/bin/python nar.py pick [N3a ...]         transcribe, score, choose, trim, write timing.json
#   /home/user/w/ve/bin/python nar.py show                   what was chosen, and any take whose words differ from the script
import json,subprocess,base64,sys,re,os,glob,difflib,concurrent.futures as cf
H='/home/user/w/mk';D=H+'/nar';os.makedirs(D,exist_ok=True)
VO='AXdMgz6evoL7OPd7eU12';TAKES=3
# directions: a tag before the line, and tags placed before a phrase inside it (the phrase must be in the line as written in script.md)
TAG={
'N0a':('[warm, unhurried]',[]),
'N0b':('[matter-of-fact]',[]),
'N1':('',[]),
'N2a':('[lightly, explaining]',[('usually billions', '[dry] usually billions')]),
'N2b':('[fond]',[('Each is', '[precise] Each is')]),
'N3a':('[dry, amused]',[('the train', '[listing, light] the train'), ('the moon is', '[deadpan] the moon is')]),
'N3b':('[patient, precise]',[]),
'N3c':('[amused]',[('The last thing', '[dry] The last thing')]),
'N4':('[precise, fond]',[]),
'N5':('[brisk]',[('Fifteen slots there', '[quieter] Fifteen slots there')]),
'N6a':('[clear, unhurried]',[('Great question!', '[quoting, lightly] Great question!'),('Choosing the next word', '[plain] Choosing the next word'),('Three feelers', '[explaining] Three feelers')]),
'N6b':('[explaining carefully]',[]),
'N6c':('[plain]',[('The total is', '[precise] The total is')]),
'N7':('[clear, precise]',[('Each forty millimetres', '[firm] Each forty millimetres'),("Great's mismatch", "[dry] Great's mismatch")]),
'N8a':('[explaining, with relish]',[]),
'N8b':('[warm, pleased]',[]),
'N9a':('[explaining]',[]),
'N9b':('[brisk]',[('We built the table.', '[plain, proud] We built the table.')]),
'N9c':('[firm]',[('But the right answers', '[pointed] But the right answers'),('So after each row', '[precise] So after each row'),('Now, in one row', '[plain] Now, in one row')]),
'N9d':('[rueful, dry]',[]),
'N10':('[brisk]',[("Hot's rod stands", "[pleased] Hot's rod stands")]),
'N11a':('[matter-of-fact]',[("The tea's thermometer", "[dry] The tea's thermometer")]),
'N11b':('[plain]',[('At the hottest', '[dry] At the hottest')]),
'N12':('[clear, precise]',[]),
'N13':('[calm, steady]',[]),
'N13b':('[gentle]',[]),
'N13c':('[dry, thoughtful]',[('Language models', '[plain] Language models')]),
'N14a':('[considered, honest]',[]),
'N14b':('[lightly, rueful]',[]),
'N14c':('[simply]',[('And me.', '[very quiet] And me.')]),
'N15a':('[plain, a little wry]',[]),
'N15b':('[warm, gentle]',[("It won't say", "[dry, fond] It won't say")]),
}
def lines():
    o={}
    for l in open(H+'/script.md'):
        m=re.match(r'(N\d+[a-z]?)\s+(.*)',l)
        if m:o[m[1]]=m[2].strip()
    return o
def tagged(k,s):
    pre,ins=TAG.get(k,('',[]))
    s=s.replace('[pause]','...')
    for a,b in ins:
        if a not in s:print('!! direction anchor not found',k,repr(a),file=sys.stderr);continue
        s=s.replace(a,b,1)
    return (pre+' '+s).strip()
def gen(a):
    k,n,text=a;f=f'{D}/{k}_{n}'
    if os.path.exists(f+'.mp3'):
        try:old=json.load(open(f+'.txt.json'))['text']
        except Exception:old=None
        if old==text:return k,n,'have'
        os.makedirs(D+'/old',exist_ok=True)          # the line changed: keep the old take aside and record again
        for e in('.mp3','.json','.txt.json','.stt.json','.wav'):
            if os.path.exists(f+e):os.replace(f+e,f'{D}/old/{k}_{n}{e}')
    err=''
    for tr in range(3):
        r=subprocess.run(['curl','-s','-X','POST','https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_192','-H','content-type: application/json',
            '-d',json.dumps(dict(model_id='eleven_v4',inputs=[dict(text=text,voice_id=VO)],settings=dict(stability=.35)))],capture_output=True,text=True)
        try:
            d=json.loads(r.stdout);open(f+'.mp3','wb').write(base64.b64decode(d['audio_base64']));json.dump(d.get('alignment') or d.get('normalized_alignment'),open(f+'.json','w'));json.dump(dict(text=text),open(f+'.txt.json','w'));return k,n,'ok'
        except Exception as e:err=r.stdout[:300]
    return k,n,'FAILED '+err
def words(f):
    d=json.load(open(f));out=[];w='';t0=None;br=0;te=0
    for c,s,e in zip(d['characters'],d['character_start_times_seconds'],d['character_end_times_seconds']):
        if c=='[':br=1;continue
        if c==']':br=0;continue
        if br:continue
        if c.isspace():
            if w:out.append([w,t0,te]);w='';t0=None
            continue
        if t0 is None:t0=s
        w+=c;te=e
    if w:out.append([w,t0,te])
    return out
norm=lambda s:re.sub(r'[^a-z0-9 ]','',re.sub(r'\[.*?\]','',s.replace('-',' ')).lower()).split()
def stt(f):
    c=f[:-4]+'.stt.json'
    if os.path.exists(c):return json.load(open(c))
    for model in('scribe_v2','scribe_v1'):
        r=subprocess.run(['curl','-s','-X','POST','https://api.elevenlabs.io/v1/speech-to-text','-F','model_id='+model,'-F','file=@'+f],capture_output=True,text=True)
        try:
            d=json.loads(r.stdout)
            if 'text' in d:json.dump(d,open(c,'w'));return d
        except Exception:pass
    return {'text':''}
def score(a):
    k,f,text=a
    import parselmouth,numpy as np
    d=stt(f);want=norm(text);got=norm(d.get('text',''))
    sim=difflib.SequenceMatcher(None,want,got).ratio()
    w=f[:-4]+'.wav';subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ac','1','-ar','22050',w])
    s=parselmouth.Sound(w);p=s.to_pitch(.01,90,450).selected_array['frequency'];p=p[p>0];sd=float((12*np.log2(p/np.median(p))).std()) if len(p) else 0.
    ws=words(f[:-4]+'.json');dur=ws[-1][2]-ws[0][1] if ws else 0;rate=len(ws)/max(dur,.1)
    return k,f,round(sim,3),round(sd,2),round(rate,2),d.get('text','')
if __name__=='__main__':
    cmd=sys.argv[1];L=lines();ks=sys.argv[2:] or list(L)
    if cmd=='gen':
        jobs=[(k,n,tagged(k,L[k])) for k in ks for n in range(TAKES)]
        with cf.ThreadPoolExecutor(4) as ex:
            for x in ex.map(gen,jobs):print(*x,flush=True)
    elif cmd=='pick':
        T=json.load(open(H+'/timing.json')) if os.path.exists(H+'/timing.json') else {}
        jobs=[(k,f,L[k]) for k in ks for f in sorted(glob.glob(f'{D}/{k}_[0-9].mp3'))]
        with cf.ThreadPoolExecutor(3) as ex:R=list(ex.map(score,jobs))
        best={}
        for k,f,sim,sd,rate,txt in R:
            ok=sim>=.97;sc=(100 if ok else 0)+sim*20+sd-max(0,rate-2.9)*3
            print(k,os.path.basename(f),'sim',sim,'pitch sd',sd,'words/s',rate,'' if ok else '  HEARD: '+txt[:160])
            if k not in best or sc>best[k][1]:best[k]=(f,sc,ok)
        for k,(f,sc,ok) in best.items():
            ws=words(f[:-4]+'.json');a=max(0.,ws[0][1]-.06);b=ws[-1][2]+.30;o=f'{D}/{k}.wav'
            subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ss','%.3f'%a,'-to','%.3f'%b,'-ac','1','-ar','48000','-af','afade=t=out:st=%.3f:d=0.12'%(b-a-.12),o])
            T[k]=dict(dur=round(b-a,3),words=[[w,round(s-a,3),round(e-a,3)] for w,s,e in ws],file=o,take=os.path.basename(f),clean=ok)
            if not ok:print('!! no clean take for',k)
        json.dump(T,open(H+'/timing.json','w'),indent=0);print('timing.json',len(T),'lines')
    elif cmd=='show':
        T=json.load(open(H+'/timing.json'));tot=0
        for k in L:
            q=T.get(k);tot+=q['dur'] if q else 0
            print(k,q and q['take'],q and '%.2f s'%q['dur'],'' if (q and q['clean']) else '!! check')
        print('spoken %.1f s'%tot)
