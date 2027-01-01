import sys
from PIL import Image
n=sys.argv[2:]; c=min(5,len(n)); r=-(-len(n)//c); o=Image.new('RGB',(360*c,640*r))
for i,k in enumerate(n): o.paste(Image.open(f'work/{k}.jpg').resize((360,640)),(i%c*360,i//c*640))
o.save(sys.argv[1])
