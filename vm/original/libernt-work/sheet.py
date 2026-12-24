import glob
from PIL import Image,ImageDraw
fs=sorted(glob.glob('burst/*.png')); W,H=320,180
im=Image.new('RGB',(W*7,(H+12)*((len(fs)+6)//7))); d=ImageDraw.Draw(im)
for i,f in enumerate(fs):
    x,y=i%7*W,i//7*(H+12); im.paste(Image.open(f).convert('RGB').resize((W-4,H)),(x,y)); d.text((x,y+H),f[6:20],fill='yellow')
im.save('sheet.png')
