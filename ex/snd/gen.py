"""Sounds from ElevenLabs for "Is the Tea Hot?".   python gen.py OUTDIR [name ...]     several takes of each; what exists is kept.
Loops (L) join end to start."""
import json,subprocess,sys,os,concurrent.futures as cf
D=sys.argv[1];os.makedirs(D,exist_ok=True)
dry=', very close microphone, dry, no echo, no music'
S={ # name: (words, seconds, takes, loop)
'seat':("one heavy engraved brass plate sliding down into a slotted brass holder and seating with a firm short clunk"+dry,1.0,4,0),
'pins':("a row of seven tiny spring-loaded steel pins dropping one after another onto a brass edge, very delicate"+dry,.8,4,0),
'step':("one step of a heavy brass indexing wheel locking into place, soft low clunk with a small metallic click"+dry,.8,4,0),
'touch':("one soft clear touch of a brass bar coming to rest on a brass rod, single small ring"+dry,1.0,4,0),
'lower':("a long brass bar let down slowly on two fine chains, quiet even ratchet clicks"+dry,2.5,2,0),
'latch':("a small brass spring latch snapping open and a metal plate sliding out onto a hook, light clink"+dry,1.0,4,0),
'chain':("fine roller chain running steadily over brass sprockets, oily and smooth, even speed"+dry,8,2,1),
'gear':("large clockwork gear train turning slowly, oily, quiet, regular soft ticking"+dry,10,3,1),
'wheel':("a small steel wheel rolling on a turning brass disc, faint smooth whisper"+dry,8,2,1),
'cords':("dozens of thin silk cords creeping slowly over small brass pulleys, faint dry rustle and tiny creaks"+dry,8,3,1),
'rods':("tall brass rods sliding slowly upward in brass guides, airy metallic whisper"+dry,4,2,0),
'levers':("rows of small brass levers tilting one after another, a light clicking ripple"+dry,3,2,0),
'slide':("a small brass pulley pushed along a brass lever by hand, short smooth metal slide ending in a soft click"+dry,1.2,4,0),
'lift':("a small steel wheel lifted off a brass disc by hand, faint ring and a soft click"+dry,1.0,3,0),
'shake':("small eccentric cams knocking gently and irregularly against brass rods, quick light taps"+dry,8,2,1),
'round':("hundreds of tiny brass pulleys all shifting a little at the same moment, one soft rattling wave, like a handful of fine chain set down"+dry,1.2,4,0),
'creep':("hundreds of tiny brass pulleys creeping along their levers at once, a long soft rattle like fine rain on a tin roof that slowly settles"+dry,6,2,0),
'clamps':("a long row of small brass clamps closing one after another very fast, crisp clicks running away into the distance"+dry,2.0,3,0),
'lamp':("an old heavy electric light switch thrown once in a large empty stone hall, one clunk with a long natural echo, no music",2.5,4,0),
'bulb':("a tiny old filament bulb coming on, faint glassy tick and a very soft electric hum"+dry,1.2,3,0),
'release':("an iron brake lever released in a large stone hall, a chain takes up a weight and a heavy wheel slowly begins to turn, no music",5,3,0),
'weight':("a heavy iron weight sinking slowly on a chain through a winch, deep quiet clank about once a second, large hall, no music",8,2,1),
'room':("empty museum gallery at night, very quiet room tone, a clock far away, faint wind outside tall windows, no music",22,2,1),
'dawn':("early morning in an empty museum gallery, one blackbird and a few distant birds heard through tall closed windows, very quiet, no music",22,2,0),
'cards':("a hundred stiff paper cards fluttering down through the air and landing on a stone floor one after another over five seconds, large quiet hall, no music",6,3,0),
'land':("one stiff paper card landing flat on a stone floor, soft light slap"+dry,.6,4,0),
'pick':("one stiff paper card picked up from a stone floor, soft scrape"+dry,.8,3,0),
'tap':("one very soft tap of a fingertip on a glass phone screen"+dry,.5,4,0),
'send':("a very soft short airy swish, a phone message being sent"+dry,.6,3,0),
'photo':("a stiff glossy photograph slid down into a brass slot, soft scrape and a small click"+dry,1.0,3,0),
'crowd':("a thousand small clockwork machines ticking and clacking in the open air at night, heard from among them, light wind, no music",14,3,1),
'far':("a soft wide shimmering murmur of millions of tiny metallic clicks far below, like rain on leaves or distant surf, high wind at night, no music",16,3,1),
'wind':("soft steady wind over open hills at night, no birds, no music",14,2,1),
# second round: what the first words did not give
'knife':("heavy knife switch thrown once: one loud metallic clack in an empty stone hall, long reverb tail",2.5,4,0),
'breaker':("big industrial breaker lever thrown, single deep metal clunk, empty hall reverb",2.5,4,0),
'chain2':("bicycle chain running smoothly over a sprocket, steady quick soft clicking, close",8,3,1),
'whirr':("small metal wheel rolling smoothly on a flat metal plate, soft steady low whirr",8,3,1),
'winch':("old iron winch turning slowly, single deep ratchet clank every second, quiet",8,3,1),
'tubes':("thin brass tubes sliding inside each other, soft metallic scrape, close",3,3,0),
'beads':("a string of small metal beads poured slowly onto a wooden table, fine soft rattle, close",4,3,0),
'field':("thousands of mechanical clocks ticking at once, dense soft ticking, outdoors at night, light wind",14,3,1),
'ticks':("one tiny brass gear tooth click, very short and dry",.5,4,0),
'lark':("first light over wide open countryside, a skylark high up, light wind, very quiet, no music",12,3,0)}
def go(a):
    k,n=a;p,d,_,lp=S[k];o=f'{D}/{k}_{n}.mp3'
    if os.path.exists(o):return k,n,'have'
    b=dict(text=p,duration_seconds=max(.5,d),model_id='eleven_text_to_sound_v3',prompt_influence=.45)
    if lp:b['loop']=True
    for i in range(3):
        r=subprocess.run(['curl','-s','-m','180','-X','POST','https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192','-H','xi-api-key: x','-H','content-type: application/json','-d',json.dumps(b),'-o',o+'.part','-w','%{http_code}'],capture_output=True,text=True)
        if r.stdout.strip()=='200':os.replace(o+'.part',o);return k,n,'ok'
    return k,n,'FAILED '+r.stdout+' '+open(o+'.part',errors='replace').read(300)
if __name__=='__main__':
    want=sys.argv[2:] or list(S)
    with cf.ThreadPoolExecutor(4) as ex:
        for x in ex.map(go,[(k,n) for k in want for n in range(S[k][2])]):
            if x[2]!='have':print(*x,flush=True)
