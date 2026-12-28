# Yesha | news post | Florida adds Ireland, Netherlands, Belgium to its Israel-boycott list (JPost 27.12.2026)
import os
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(HERE+'/../../..')
FONT=ROOT+'/fonts/HaimClassicv2FM-Bold.ttf'
NAVY,BLUE,MID,LB,ICE,DEEP,WHITE=(23,64,104),(37,102,162),(37,135,190),(39,164,209),(232,242,248),(14,42,71),(255,255,255)
W,H=1080,1350
f=lambda s:ImageFont.truetype(FONT,s)
im=Image.new('RGB',(W,H),ICE); d=ImageDraw.Draw(im)
def t(xy,s,size,fill,anchor='ra'):
    d.text(xy,s,font=f(size),fill=fill,anchor=anchor,direction='rtl')
# top deep band, slanted bottom edge
d.polygon([(0,0),(W,0),(W,600),(0,660)],fill=DEEP)
d.polygon([(0,660),(W,600),(W,616),(0,676)],fill=LB)
logo=Image.open(ROOT+'/clients/yesha/logo_white.png').convert('RGBA'); lw=150
logo=logo.resize((lw,int(logo.height*lw/logo.width))); im.paste(logo,(W-60-lw,50),logo)
# label box
lab='מהעולם'; fl=f(40); bw=d.textlength(lab,font=fl,direction='rtl')+44
d.rectangle([60,64,60+bw,124],fill=BLUE); t((60+bw/2,94),lab,40,WHITE,'mm')
t((W-60,200),'פלורידה',150,WHITE)
t((W-60,362),'מגיבה לחרם',104,LB)
t((W-62,488),'נגד מוצרי ההתיישבות',58,WHITE)
# three country rows
rows=[('אירלנד','חוק שאוסר יבוא מוצרים מההתיישבות'),
      ('הולנד','צו שאוסר יבוא מוצרים מההתיישבות'),
      ('בלגיה','איסור יבוא, וחסימת מטוסי נשק לישראל')]
y=725
for i,(c,r) in enumerate(rows):
    d.rectangle([60,y,W-60,y+118],fill=WHITE)
    d.rectangle([W-72,y,W-60,y+118],fill=BLUE)
    t((W-100,y+18),c,58,NAVY)
    t((W-100,y+80),r,32,MID)
    # number tag on left
    d.rectangle([60,y,178,y+118],fill=NAVY); t((119,y+59),str(i+1),64,WHITE,'mm')
    y+=138
t((W-60,y+20),'נוספו לרשימת המחרימים של מדינת פלורידה.',40,NAVY)
t((W-60,y+75),'המשמעות: קרן הפנסיה של פלורידה לא תשקיע בהן.',40,BLUE)
d.rectangle([0,H-20,W,H],fill=NAVY)
t((W-60,H-62),'מקור: ג׳רוזלם פוסט, 27.12.2026',26,MID)
im.save(HERE+'/post.jpg',quality=95); print('ok')
