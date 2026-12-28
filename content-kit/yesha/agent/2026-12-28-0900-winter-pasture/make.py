# Yesha | evergreen post | winter pasture on the hills (photo from the Chanukah farms project archive)
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../../..')
FONT=ROOT+'/fonts/HaimClassicv2FM-Bold.ttf'
NAVY,BLUE,MID,LB,ICE,DEEP,WHITE=(23,64,104),(37,102,162),(37,135,190),(39,164,209),(232,242,248),(14,42,71),(255,255,255)
W,H=1080,1350
f=lambda s:ImageFont.truetype(FONT,s)
ph=Image.open(HERE+'/photo.jpg').convert('RGB')
sc=W/ph.width; ph=ph.resize((W,int(ph.height*sc)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
ph=ImageEnhance.Color(ph).enhance(1.08)
top=int(ph.height*0.30); ph=ph.crop((0,top,W,top+H))
im=ph.copy()
g=Image.new('L',(1,H),0)
for y in range(H): g.putpixel((0,y),int(170*max(0,min(1,(y-600)/330))))
im=Image.composite(Image.new('RGB',(W,H),DEEP),im,g.resize((W,H)))
tg=Image.new('L',(1,H),0)
for y in range(220): tg.putpixel((0,y),int(110*(1-y/220)))
im=Image.composite(Image.new('RGB',(W,H),DEEP),im,tg.resize((W,H)))
d=ImageDraw.Draw(im,'RGBA')
def t(xy,s,size,fill,anchor='ra'):
    d.text(xy,s,font=f(size),fill=fill,anchor=anchor,direction='rtl')
# slanted navy panel at bottom, ice stripe
d.polygon([(0,930),(W,1010),(W,H),(0,H)],fill=NAVY)
d.polygon([(0,904),(W,984),(W,1010),(0,930)],fill=LB)
# vertical ice tag top-left
logo=Image.open(ROOT+'/clients/yesha/logo_white.png').convert('RGBA'); lw=150
logo=logo.resize((lw,int(logo.height*lw/logo.width)))
sh=Image.new('RGBA',logo.size,(0,0,0,0)); sh.putalpha(logo.split()[3].point(lambda a:int(a*0.45)))
sh=sh.filter(ImageFilter.GaussianBlur(6)); im.paste((0,0,0),(W-60-lw+2,52),sh); im.paste(logo,(W-60-lw,50),logo)
lab='עונות ביהודה ושומרון'; fl=f(36); bw=d.textlength(lab,font=fl,direction='rtl')+40
d.rectangle([60,60,60+bw,116],fill=BLUE); t((60+bw/2,88),lab,36,WHITE,'mm')
# headline straddling the cut
hl='החורף הירוק'; fh=f(150)
for dx,dy,c in [(6,6,DEEP),(0,0,WHITE)]:
    d.text((W-60+dx,830+dy),hl,font=fh,fill=c,anchor='rs',direction='rtl')
t((W-60,1060),'אחרי הגשמים הגבעות מוריקות,',50,WHITE)
t((W-60,1122),'והעדרים יוצאים שוב למרעה.',50,LB)
d.line([(W-60,1215),(W-260,1215)],fill=LB,width=4)
t((W-60,1236),'החוות ביהודה ושומרון, גם בחורף, על הגבעה.',34,ICE)
t((60,H-40),'צילום: ארכיון',22,(200,220,235),'ls')
im.save(HERE+'/post.jpg',quality=95); print('ok')
