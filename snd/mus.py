import json,subprocess,sys
import concurrent.futures as cf
ST="Instrumental, no vocals. Elegant playful clockwork chamber music, museum-like, warm and witty, recorded dry and close: celesta, glockenspiel, pizzicato strings, bassoon, harp, woodblock ticks, tiny bells. Key of D major, about 96 bpm. "
Q={'m1':(17,"Solo celesta and soft harp, a quiet cosy motif, gentle, sparse, like a music box in a still room. Starts softly, slow."),
'm2':(26,"Light pizzicato waltz with ticking woodblock, curious and cheerful, small ensemble, building slightly, like brass mechanisms starting up."),
'm3':(46,"Slow curious tiptoe: bassoon and celesta with soft ticking, notes placed one at a time with silence between, quiet mysterious suspense, leaving lots of space for a narrator."),
'm4':(24,"Interlocking arpeggios like gears: pizzicato and harp layers entering one by one, strings swelling gradually, growing wonder, big warm climax at the end."),
'm5':(19,"Hushed tremolo strings and shimmering bells, held breath suspense, very quiet, slowly rising, then stops suddenly on a soft chord at about fifteen seconds."),
'm6':(62,"Joyful interlocking clockwork orchestra that accelerates from moderate to very fast, pizzicato, glockenspiel, woodwinds, bright brass accents, growing grand and exuberant, machine running at full speed, big ending flourish."),
'm7':(14,"The energy drains away: slowing pizzicato, descending celesta, single low bassoon notes, winding down to almost nothing."),
'm8':(16,"Solo celesta, the opening music box motif returns, very slow, gentle, rueful, fading into silence, last tiny note.")}
def go(a):
    k,n=a;d,p=Q[k]
    r=subprocess.run(['curl','-s','-X','POST','https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192','-H','content-type: application/json','-d',json.dumps(dict(prompt=ST+p,music_length_ms=d*1000,model_id='music_v2_5',force_instrumental=True)),'-o',f'{k}_{n}.mp3','-w','%{http_code}'],capture_output=True,text=True);return k,n,r.stdout
with cf.ThreadPoolExecutor(2) as ex:
    for x in ex.map(go,[(k,n) for n in range(2) for k in Q]):print(x,flush=True)
