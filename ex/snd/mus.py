"""Music from ElevenLabs for "Is the Tea Hot?": nine pieces, each a plan of sections whose lengths are taken from the film.   python mus.py OUTDIR PIECE[,PIECE] [takes] [--ref SONGID a b]
Times are seconds of the film (film.json, data/tl.json). All in D major, 84 beats a minute, small chamber group; the theme is five rising notes, the question IS THE TEA HOT ?"""
import json,subprocess,sys,os,concurrent.futures as cf
G=['instrumental chamber score for a quiet documentary film','felt piano, celesta, harp, pizzicato strings, clarinet, bassoon, small warm string section','D major','84 BPM','recorded close in a quiet wooden room, natural instruments','precise, curious, gently witty','sparse and soft, leaving room for a narrator','high quality film score production']
N=['vocals','choir','humming','drum kit','electronic beats','synthesizer pads','trailer percussion','loud hits','distortion','busy melody']
P={ # piece: [(from, to, name, what)]
'a':[(.8,9.8,'Night',['almost silent','one soft felt piano note every few seconds','faint high string harmonics','an empty room at night']),
     (9.8,23.2,'Question',['a slow simple five-note rising melody on felt piano, asked like a question, left open','soft harp','very quiet']),
     (23.2,38.5,'Paper',['light falling figures on celesta and harp, like sheets of paper drifting down','soft pizzicato','amused and curious']),
     (38.5,45.,'Where from',['the falling figures stop','one held low viola note','suspended, unanswered, very quiet']),
     (45.,50.8,'Waiting',['a quiet ticking pulse begins in pizzicato cellos and soft woodblock','expectation slowly growing']),
     (50.8,58.6,'The machine',['the reveal: warm strings, celesta, harp and a soft French horn open up','the five-note rising melody full and shining','wonder','the fullest moment of the piece']),
     (58.6,81.7,'At work',['quiet again under a narrator','steady light clockwork accompaniment in pizzicato and harp','clarinet hints at the melody','patient, warm']),
     (81.7,97.6,'Small',['thins out step by step','a few single celesta notes','last soft open chord, then silence'])],
'b':[(112.3,132.3,'One word at a time',['light clockwork: pizzicato strings and celesta','the melody grows by one note at a time','bassoon answers politely','playful, tidy']),
     (132.3,139.9,'Slower',['slows down','ends on an open waiting chord']),
     (139.9,157.2,'Thirteen steps',['very sparse','single harp and celesta notes at different heights with silence between them','careful, attentive']),
     (157.2,179.,'Turning',['a slow circling figure on harp and low clarinet, like a ring turning','searching, very quiet']),
     (179.,199.5,'Lamps',['warm strings join very softly','a gentle glow, three soft chords light up one after another','tender']),
     (199.5,216.9,'Nothing gets through',['the melody drops out','only the empty accompaniment keeps turning, hollow and slightly comic','dry pizzicato, stops abruptly at the end'])],
'c':[(216.9,229.7,'Eight rods',['eight separate slow pizzicato notes, one after another, each a different height','calm, exact']),
     (229.7,247.,'Halfway',['interlocking patterns of pizzicato, harp and marimba, three against two','precise, clear, light']),
     (247.,257.7,'A hundred billion',['the pattern multiplies, layer upon layer, growing','strings enter underneath']),
     (257.7,272.7,'Two walls',['full clockwork, warm driving strings, still soft','bright celesta on top','forward motion']),
     (272.7,284.6,'The bar',['held back, suspense','quiet tremolo strings slowly rising','almost no notes']),
     (284.6,294.,'The answer',['a neat little cadence on celesta, harp and strings','satisfied, finished, last chord rings out'])],
'd':[(294.5,304.4,'Nowhere',['a solo clarinet with long silences','open, puzzled, very quiet']),
     (304.4,316.4,'Two pulleys',['two dry pizzicato gestures with silence between them','quiet, matter-of-fact']),
     (316.4,327.4,'Random',['single plucked notes at random, no tune, no pulse, clumsy and wrong','comic']),
     (327.4,341.6,'Correcting',['the random notes begin to repeat and correct themselves','slowly a five-note melody is found','the pulse picks up']),
     (341.6,353.4,'Almost',['a stumbling little tune that keeps starting over and gets further every time','pizzicato, clarinet, celesta','funny, eager']),
     (353.4,358.5,'All fifty-six',['everything falls into place, bright full pattern, the melody complete at last','warm strings']),
     (358.5,370.,'Clamped',['slows down and settles on one calm chord','quiet, still, final'])],
'e':[(370.4,375.6,'Three times the same',['the same short pizzicato figure three times, exactly alike','dry']),
     (375.6,397.2,'Tipsy',['a slightly tipsy slow waltz in 3/4','glockenspiel, clarinet and pizzicato, wobbling, unsure where the beat will fall','light, amused, quiet','ends with a small slide'])],
'f':[(397.6,405.1,'A gap',['very quiet held string harmonics','the five-note melody on felt piano with one note missing, a silence in its place']),
     (405.1,411.5,'Holding',['almost silence','one low held note']),
     (411.5,426.3,'As if nothing were missing',['light clockwork returns, innocent, a little sly','clarinet and pizzicato']),
     (426.3,440.,'Paper again',['falling figures on celesta and harp, like sheets of paper drifting down','darker than before, minor colour']),
     (440.,460.4,'Where the steam came from',['tender warm strings, very soft','felt piano, the five-note melody understood at last','quiet sadness and calm','ends softly'])],
'g':[(461.2,473.,'Moon',['a cool slow nocturne, celesta and harp','moonlight, minor colour','sparse']),
     (473.,483.9,'Wrong',['one wrong note stays in the air','quiet, uneasy, polite']),
     (483.9,495.,'Counting',['dry soft pizzicato, counting','neutral, even']),
     (495.,503.5,'As always',['the light clockwork accompaniment as at the start, unchanged','pizzicato and celesta']),
     (503.5,521.8,'Look',['opens up, warmer and hopeful','clarinet and strings, major','gentle, ends on an open chord'])],
'h':[(522.2,531.,'One row',['one small clockwork pattern on pizzicato and celesta alone','then a second and a third copy join']),
     (531.,544.4,'Wales',['grows into a vast slow orchestral swell','low strings, French horns, shimmering high strings, thousands of tiny plucked notes','awe, enormous space','the peak at the very end']),
     (544.4,547.4,'One word',['sudden hush','a single high held note']),
     (547.4,560.6,'Too many',['wide quiet strings, high and slow','wonder and unease','fades to nothing, first light'])],
'i':[(573.6,583.6,'Morning',['the five-note rising melody once more on felt piano, simple, unhurried','harp','morning light, warm']),
     (583.6,597.6,'Last',['small string section joins','the melody comes home, full gentle cadence in D major','last chord rings out and fades to silence'])]}
def plan(k,ref=None):
    C=[]
    for i,(a,b,n,st) in enumerate(P[k]):
        c=dict(text=f'[{n}]',duration_ms=max(3000,round((b-a)*1000)),positive_styles=(G+st) if i==0 else ['instrumental','D major','84 BPM','sparse and soft']+st,negative_styles=N,context_adherence='high')
        if ref:c['conditioning_ref']=dict(song_id=ref[0],range=dict(start_ms=int(ref[1]*1000),end_ms=int(ref[2]*1000)));c['condition_strength']=ref[3] if len(ref)>3 else 'low'
        C.append(c)
    return dict(chunks=C)
def go(a):
    D,k,n,ref=a;o=f'{D}/{k}_{n}.mp3'
    if os.path.exists(o):return o,'have'
    b=dict(composition_plan=plan(k,ref),model_id='music_v2_5',seed=100+n*7,store_for_inpainting=True)
    for i in range(2):
        r=subprocess.run(['curl','-s','-m','600','-D',o+'.head','-X','POST','https://api.elevenlabs.io/v1/music?output_format=mp3_48000_192','-H','xi-api-key: x','-H','content-type: application/json','-d',json.dumps(b),'-o',o+'.part','-w','%{http_code}'],capture_output=True,text=True)
        if r.stdout.strip()=='200':
            os.replace(o+'.part',o);h=open(o+'.head').read().lower();s=[l.split(':',1)[1].strip() for l in h.splitlines() if l.startswith('song-id') or l.startswith('song_id')];return o,'ok',s[:1]
    return o,'FAILED '+r.stdout+' '+open(o+'.part',errors='replace').read(500)
if __name__=='__main__':
    D=sys.argv[1];K=sys.argv[2].split(',');T=int(sys.argv[3]) if len(sys.argv)>3 and sys.argv[3].isdigit() else 3;ref=None
    if '--ref' in sys.argv:i=sys.argv.index('--ref');ref=(sys.argv[i+1],float(sys.argv[i+2]),float(sys.argv[i+3]),*sys.argv[i+4:i+5])
    os.makedirs(D,exist_ok=True)
    with cf.ThreadPoolExecutor(2) as ex:
        for x in ex.map(go,[(D,k,n,ref) for k in K for n in range(T)]):print(*x,flush=True)
