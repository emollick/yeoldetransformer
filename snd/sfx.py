import json,subprocess,concurrent.futures as cf
S={'clack':("single crisp heavy brass mechanism click-clack, indexing wheel locking into place, close dry recording",1.0),
'clack2':("single brass geneva wheel step, metallic clunk with small ring, close, dry",1.0),
'comb':("row of seven small spring-loaded brass pins dropping onto a metal edge, delicate tik-tik-tik, close",.8),
'tick':("single small clock escapement tick, very dry close",.5),
'key':("antique piano-like enamel key pressed, soft wooden and brass thunk with linkage rattle",.8),
'gate':("small brass gate snaps open and a metal plate slides out and drops onto a hook, clink",1.0),
'plate':("heavy engraved brass plate drops into a slot and seats with a solid clunk and slight ring",1.0),
'chain':("roller chain running smoothly and fast over sprockets in an old machine, loop, close",6),
'bell':("single small bright shop counter bell ding, long clean decay, close",3),
'disc':("smooth low whirr of brass disc and wheel rolling, gentle friction hum, loop",6),
'gears':("large quiet brass gear train running, oily, clockwork, rhythmic, hall ambience, loop",8),
'fly':("huge cast iron flywheel turning steadily, low whoosh and rumble, old machine hall, loop",8),
'strings':("many taut silk cords sliding over hundreds of small brass pulleys, whispering soft rustle and faint squeaks, loop",8),
'organ':("a rank of tall brass rods sliding up and down in tubes, soft airy metallic shimmer",4),
'bar':("heavy brass bar lowering slowly then touching metal with a single clear clink",2.5),
'release':("large iron brake lever thrown, heavy clunk, chain takes up weight with creak, big wheel starts turning",5),
'stop':("large machine winding down, brake squeal soft, gears slowing to a stop, final single clunk, silence",8),
'tea':("china teacup set softly on saucer with a spoon, tiny clink, quiet room",2),
'pour':("tea being poured into a china cup, soft, warm, quiet room",4),
'room':("quiet large plaster gallery room tone, distant clock, faint birds through tall windows, very soft",12),
'wind':("winch chain with a heavy weight descending slowly, deep occasional link clank",6),
'cams':("slow camshaft with rollers following, soft rhythmic oily clunks, loop",6)}
def go(k):
    p,d=S[k];o=[]
    for n in range(2):
        r=subprocess.run(['curl','-s','-X','POST','https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_192','-H','content-type: application/json','-d',json.dumps(dict(text=p,duration_seconds=max(.5,d),model_id='eleven_text_to_sound_v3',prompt_influence=.5)),'-o',f'{k}_{n}.mp3','-w','%{http_code}'],capture_output=True,text=True);o.append(r.stdout)
    return k,o
with cf.ThreadPoolExecutor(3) as ex:
    for x in ex.map(go,S):print(x,flush=True)
