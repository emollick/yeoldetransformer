# several pictures side by side: sheet.py out.png scale a.png b.png ...
import sys
from PIL import Image
out,sc=sys.argv[1],float(sys.argv[2]);im=[Image.open(f).convert('RGB') for f in sys.argv[3:]]
im=[i.resize((int(i.width*sc),int(i.height*sc)),Image.LANCZOS) for i in im]
w=sum(i.width for i in im)+12*(len(im)-1);h=max(i.height for i in im);o=Image.new('RGB',(w,h),(90,90,90));x=0
for i in im:o.paste(i,(x,0));x+=i.width+12
o.save(out);print(o.size)
