# gen.py : music and sound effects for THE WORKS (the making-of), from ElevenLabs. Two takes of each; skips files that exist.
#   python3 gen.py [mus|sfx]
import json,subprocess,sys,os,concurrent.futures as cf
os.chdir(os.path.dirname(os.path.abspath(__file__)))
ST=("Instrumental, no vocals. Intimate, witty chamber music for a documentary that explains a drawing of a clockwork machine, recorded dry and close: "
    "celesta, harp, pizzicato strings, bassoon, clarinet, glockenspiel, soft woodblock ticks. Key of D major, about 92 bpm. "
    "Quiet and sparse throughout, leaving plenty of room for a narrator's voice; no drums, no loud hits. ")
MUS={'w2':(30,"Hesitant pizzicato that keeps stumbling and correcting itself, a few wrong-sounding notes that slowly settle into a neat little tune by the end, amused and light."),
'w3':(62,"Slow curious tiptoe: celesta and bassoon placing notes one at a time with silence between, soft pizzicato steps, gentle mystery, like turning the pages of an engineer's notebook."),
'w4':(42,"Smooth rolling harp and celesta arpeggios turning like discs, a sly clarinet line on top, gently amused, steady and even."),
'w5':(56,"Interlocking arpeggios like gears: pizzicato, harp and celesta layers entering one by one, a slow warm build, cellos join near the end, rising to a modest warm peak and settling."),
'w6':(42,"Playful, slightly tipsy waltz with glockenspiel and clarinet, wobbling and unpredictable like loaded dice rolling; from about 28 seconds, hushed held strings, very quiet suspense."),
'w7':(36,"Steady quiet clockwork: a ticking pulse of pizzicato and woodblock, a calm bassoon melody walking over it, patient and orderly, ending on one soft final chord at about 32 seconds."),
'w8':(34,"Very quiet held strings and sparse celesta notes, thoughtful, honest, a little wistful, thinning out to almost nothing by the end.")}
SFX={'pen':("dip pen nib scratching steadily on thick drawing paper, drawing lines and lettering, close, dry, quiet room, loop",8),
'pencil':("fine pencil sketching quickly on drawing paper, soft scratchy strokes, close, dry",6),
'paper':("a large sheet of heavy drawing paper slid across a wooden drafting table, soft whoosh",1.5),
'erase':("rubber eraser rubbing out pencil lines on paper, brief, close, dry",2),
'office':("quiet drawing office room tone, a slow wall clock ticking far away, faint rain on a window, very soft, loop",15)}
def mus(a):
    k,n=a;d,p=MUS[k];o=f'{k}_{n}.mp3'
    if os.path.exists(o):return o,'have'
    r=subprocess.run(['curl','-s','-X','POST','https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192','-H','content-type: application/json','-d',json.dumps(dict(prompt=ST+p,music_length_ms=d*1000,model_id='music_v2_5',force_instrumental=True)),'-o',o+'.part','-w','%{http_code}'],capture_output=True,text=True)
    if r.stdout.strip()=='200':os.replace(o+'.part',o);return o,'ok'
    return o,'FAILED '+r.stdout+' '+open(o+'.part',errors='replace').read(300)
def sfx(a):
    k,n=a;p,d=SFX[k];o=f'{k}_{n}.mp3'
    if os.path.exists(o):return o,'have'
    r=subprocess.run(['curl','-s','-X','POST','https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192','-H','content-type: application/json','-d',json.dumps(dict(text=p,duration_seconds=max(.5,d),model_id='eleven_text_to_sound_v3',prompt_influence=.5)),'-o',o+'.part','-w','%{http_code}'],capture_output=True,text=True)
    if r.stdout.strip()=='200':os.replace(o+'.part',o);return o,'ok'
    return o,'FAILED '+r.stdout+' '+open(o+'.part',errors='replace').read(300)
what=sys.argv[1:] or ['mus','sfx']
with cf.ThreadPoolExecutor(2) as ex:
    if 'sfx' in what:
        for x in ex.map(sfx,[(k,n) for n in range(2) for k in SFX]):print(*x,flush=True)
    if 'mus' in what:
        for x in ex.map(mus,[(k,n) for n in range(2) for k in MUS]):print(*x,flush=True)
