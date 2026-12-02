import json,subprocess,base64,sys
V={'surrey':'j9jfwdrw7BRfcR43Qohk','peter':'Ix8C14HEHgIQkJswik2o','elizabeth':'AXdMgz6evoL7OPd7eU12','katherine':'NtS6nEHDYMQC9QczMQuq','alexis':'O4fnkotIypvedJqBp4yb','william':'TJBdgVeYqUckn8uLVJAe'}
T="""[warm, quietly amused] It was, on the face of it, a simple question.

[dry] The machine cannot see the tea. It has never met tea. It has only the five words you gave it... and a great deal of string.

[gently proud, then a long pause] The tallest word wins. [deadpan] "Great."

[patient, a little embarrassed] That is one word. To get another, it has to do all of it again."""
for n,v in V.items():
    r=subprocess.run(['curl','-s','-X','POST','https://api.elevenlabs.io/v1/text-to-dialogue?output_format=mp3_44100_128','-H','content-type: application/json','-d',json.dumps(dict(model_id='eleven_v4',inputs=[dict(text=T,voice_id=v)],settings=dict(stability=.35))),'-o',f'aud_{n}.mp3','-w','%{http_code}'],capture_output=True,text=True);print(n,r.stdout,flush=True)
