import json,subprocess,base64,sys,re,concurrent.futures as cf
VO='AXdMgz6evoL7OPd7eU12'
G={
'g1':"""[warm, unhurried, as if beginning a bedtime story] It was, on the face of it, a simple question.

[lightly] Is the tea hot?

[dry, with a small smile] There are several ways to find out.

[a beat, quietly proud] This... is one of them.""",
'g2':"""[fond, explaining carefully] The question goes in one word at a time, each on a brass tablet, filed along its edges. The filing is what the word means.

[confiding] Getting it right took rather a long time. It is called... training.""",
'g3':"""[interested] It begins with the last thing you said. Which, in this case, is a question mark.

[curious, gentle] Then round it goes, reading every tablet, that one included, and works out how much each one matters.

[dry] This is called paying attention.""",
'g3b':"""[following along, murmuring] "Is"... hardly. "The"... no. "Tea"... no. "Hot"... not really.

[delighted, realising] Ah. The question mark.

[dry, kind] So it has noticed that it is being asked something. It has not yet noticed what.""",
'g3c':"""[explaining, with relish] The more a word matters, the further out a wheel rides. And whatever it carries is wound up, and kept.""",
'g4':"""[brisk, enjoying the numbers] From there it goes to ninety-six levers, which pull on twelve strings.

[lightly] And those work two hundred and eighty-eight more levers, which pull on twenty-four strings. One for every word it has ever heard.

[dry] Its modern relations have a trillion levers. Or two. [fond] It doesn't like to be compared.""",
'g5':"""[confiding] A little wobble is added, so that it never sounds quite like a machine. How much wobble depends on the temperature. [amused, quiet] Of the tea.""",
'g5b':"""[hushed, building] Then a bar comes down... and the tallest word wins.""",
'g6':"""[flat, deadpan, after a long wait] "Great."

[patient, slightly embarrassed on its behalf] That is one word. To get another... it has to do all of that again.""",
'g7':"""[deadpan] "Great question." [aside, dry] It says that to everyone.""",
'g7b':"""[leaning in, hushed] Now it needs a noun. So it goes back round... and looks.

[soft, pleased] There.

[dry aside] When in doubt, it says... "cheese".""",
'g8':"""[quiet, amused] And all the while, the tea is cooling. The thermometer knows. [ominous, slow] The wobble dies away... and the machine... is certain.""",
'g9':"""[tired, proud, quiet] There. Three hundred and eighty-four levers, two tons of falling lead, and a furlong of string. [reading it out with satisfaction] "Great question! The tea is hot."
""",
'g10':"""[very gentle, rueful, looking into a cold cup] It was.""",
}
def go(a):
    k,n=a;f=f'n_{k}_{n}'
    for tr in range(3):
        r=subprocess.run(['curl','-s','-X','POST','https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=mp3_44100_192','-H','content-type: application/json','-d',json.dumps(dict(model_id='eleven_v4',inputs=[dict(text=G[k],voice_id=VO)],settings=dict(stability=.35)))],capture_output=True,text=True)
        try:
            d=json.loads(r.stdout);open(f+'.mp3','wb').write(base64.b64decode(d['audio_base64']));json.dump(d.get('alignment') or d.get('normalized_alignment'),open(f+'.json','w'));return k,n,'ok'
        except Exception as e:err=r.stdout[:200]
    return k,n,err
if __name__=='__main__':
    ks=sys.argv[1:] or list(G);N=3
    with cf.ThreadPoolExecutor(4) as ex:
        for x in ex.map(go,[(k,n) for k in ks for n in range(N)]):print(x,flush=True)
