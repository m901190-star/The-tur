# Yesha | feed 4:5 | seasonal verse: "ונתתי מטר ארצכם בעתו" (Deut 11:14) over green Judean Desert canyon after rain.
# Moshe's "סטרייפ" look: full-width blue stripe + centred white lines + white tag box. Photo: Moshe's own footage (IMG_4201).
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1350
ph=Image.open(HERE+'/photo.png').convert('RGB')          # 1080x1920
im=ph.crop((0,300,1080,300+H))
im=Image.blend(im,ImageEnhance.Color(im).enhance(1.15),1) if 'ImageEnhance' in globals() else im
put(im,vgrad(W,H,[(0,0.35),(0.12,0),(0.6,0),(0.8,0.5),(1,0.65)]),DEEP)
logo(im)
BY0,BY1=850,1060
m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rectangle([0,BY0,W,BY1],fill=255); put(im,m,BLUE,0.86)
text(im,(W/2,BY0+68),'ונתתי מטר ארצכם בעתו',70,WHITE,'mm')
text(im,(W/2,BY0+150),'יורה ומלקוש',70,WHITE,'mm')
d=ImageDraw.Draw(im)
lab='דברים יא, יד'; fs=44; tw_=tw(lab,fs); px,py=36,18
x0,x1=W/2-tw_/2-px,W/2+tw_/2+px; y1=BY0-12; y0=y1-fs-2*py
sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rectangle([x0,y0+8,x1,y1+8],fill=255); put(im,sh.filter(ImageFilter.GaussianBlur(10)),(0,0,0),0.35)
d.rectangle([x0,y0,x1,y1],fill=WHITE); text(im,(W/2,(y0+y1)/2),lab,fs,BLUE,'mm')
text(im,(W/2,1150),'חורף בריא מיהודה ושומרון',44,WHITE,'mm')
text(im,(W-M,H-50),'צילום: מדבר יהודה',22,WHITE,'rm',alpha=0.7)
finish(im,HERE+'/post.jpg',g=3)
print('ok')
