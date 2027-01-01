import sys
from PIL import Image
n=sys.argv[1:]; o=Image.new('RGB',(480*len(n),853))
for i,k in enumerate(n): o.paste(Image.open(f'work/{k}.jpg').resize((480,853)),(i*480,0))
o.save('work/s.jpg')
