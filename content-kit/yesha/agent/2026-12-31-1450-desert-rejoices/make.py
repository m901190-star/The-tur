# Yesha | feed 4:5 | light editorial: arch window on Moshe's footage (green desert path, Judean desert, IMG_4228 @1s, donkey on greening slope) + Isaiah 35:1
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
W,H=1080,1350
im=Image.new('RGB',(W,H),ICE)
# photo crop
ph=Image.open(HERE+'/photo.jpg').convert('RGB')
ph=ph.crop((0,120,1080,1170))
ph=ImageEnhance.Contrast(ph).enhance(1.12); ph=ImageEnhance.Color(ph).enhance(1.18); ph=ImageEnhance.Brightness(ph).enhance(0.97)
AW,AH=820,800; ax=(W-AW)//2; ay=110
ph=ph.resize((AW,int(ph.height*AW/ph.width)),Image.LANCZOS).crop((0,0,AW,AH)) if ph.height*AW/ph.width>=AH else ph.resize((int(ph.width*AH/ph.height),AH),Image.LANCZOS)
ph=ph.crop(((ph.width-AW)//2,0,(ph.width-AW)//2+AW,AH))
S=3; m=Image.new('L',(AW*S,AH*S),0); d=ImageDraw.Draw(m)
d.ellipse((0,0,AW*S,AW*S),fill=255); d.rectangle((0,AW*S//2,AW*S,AH*S),fill=255)
m=m.resize((AW,AH),Image.LANCZOS)
im.paste(ph,(ax,ay),m)
# texts
text(im,(W//2,ay+AH+70),'המדבר',96,NAVY,'mm')
text(im,(W//2,ay+AH+172),'מתחיל להוריק',96,BLUE,'mm')
text(im,(W//2,ay+AH+262),'״ישושום מדבר וציה״  |  ישעיהו לה, א',32,MID,'mm')
lg=Image.open(ROOT+'/clients/yesha/logo.png').convert('RGBA'); lw=150; lg=lg.resize((lw,int(lg.height*lw/lg.width)),Image.LANCZOS)
im.paste(lg,(W-M-lw+10,H-lg.height-40),lg)
text(im,(M,H-70),'מדבר יהודה, חורף',26,MID,'la')
im.save(HERE+'/post.jpg',quality=93)
print('ok')
