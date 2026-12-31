# Yesha | carousel 4:5 x5 | Hebrew Language Day (21 Tevet): "מילון יהודה ושומרון" - dictionary entries for community names.
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1350
PAPER=(246,249,252)
ENT=[('מעלה אדומים','ש״פ, יישוב','העלייה האדומה. על שם גוון הסלעים האדמדם בדרך מירושלים ליריחו','"ועלה... מול מעלה אדמים"','יהושע טו, ז','מ','עיר במדבר יהודה, ממזרח לירושלים','כוכב יעקב'),
     ('כוכב יעקב','ש״פ, יישוב','כינוי לגדולת עם ישראל, מתוך נבואת בלעם','"דרך כוכב מיעקב"','במדבר כד, יז','כ','יישוב בבנימין, צפונית לירושלים','פסגות'),
     ('פסגות','ש״ע, רבים','ראשי ההרים, המקום הגבוה ביותר שממנו רואים למרחוק','"עלה ראש הפסגה"','דברים ג, כז','פ','יישוב בבנימין, על ראש הר','אפרת'),
     ('אפרת','ש״פ, יישוב','השם הקדום של בית לחם ואזורה, שם נקברה רחל אמנו','"בדרך אפרתה הוא בית לחם"','בראשית לה, יט','א','יישוב בגוש עציון, מדרום לבית לחם','מעלה אדומים')]
def logo_blue(im,x,y,w=96):
    lg=Image.open(ROOT+'/clients/yesha/logo.png').convert('RGBA'); lg=lg.resize((w,int(lg.height*w/lg.width)),Image.LANCZOS); im.paste(lg,(x,y),lg)
def tabs(im,active):
    d=ImageDraw.Draw(im); letters=['א','כ','מ','פ']
    for i,L in enumerate(letters):
        y0=300+i*150; on=(L==active)
        d.rounded_rectangle([W-70,y0,W+20,y0+128],16,fill=BLUE if on else ICE)
        text(im,(W-36,y0+64),L,48,WHITE if on else MID,'mm')
def base():
    im=Image.new('RGB',(W,H),PAPER); d=ImageDraw.Draw(im)
    for y in range(180,H-120,58): d.line([(M,y),(W-110,y)],fill=(232,240,247),width=1)
    return im
out=[]
# cover
im=Image.new('RGB',(W,H),NAVY)
c,m=glow(W,H,540,600,520,BLUE,0.6); im.paste(c,(0,0),m)
for i,L in enumerate('אבגדהוזחטיכלמנסעפצקרשת'):
    x=W-M-(i%6)*160-60; y=120+(i//6)*170
    text(im,(x,y),L,150,LB,'mm',alpha=0.10)
logo(im)
text(im,(W-M,560),'יום העברית',70,LB)
headline3d(im,(W-M,650),'מילון',150,depth=12)
headline3d(im,(W-M,820),'יהודה ושומרון',110,depth=10,face_top=WHITE,face_bot=ICE)
text(im,(W-M,1010),'מה מסתתר מאחורי שמות היישובים',40,ICE)
shard(im,[(0,1180),(W,1160),(W,H),(0,H)],BLUE,1)
text(im,(W-M,1236),'כ״א בטבת, יום הולדתו של אליעזר בן־יהודה',32,WHITE)
text(im,(M,1236),'החליקו',30,ICE,'la',alpha=0.85)
finish(im,HERE+'/s1.jpg',g=4); out.append('s1.jpg')
# entries
for k,(w,pos,defi,quote,ref,L,sense2,see) in enumerate(ENT):
    im=base(); tabs(im,L); d=ImageDraw.Draw(im)
    X=W-130
    text(im,(X,110),'מילון יהודה ושומרון',30,MID)
    text(im,(M,110),f'{k+1}/4',30,MID,'la')
    d.line([(M,170),(X,170)],fill=NAVY,width=3)
    text(im,(X,250),w,124,NAVY)
    shard(im,[(X-tw(pos,32)-40,420),(X,420),(X,474),(X-tw(pos,32)-40,474)],ICE,1,shadow=False)
    text(im,(X-20,447),pos,32,BLUE,'rm')
    def wrap(t,fs,maxw):
        ls=[];cur=''
        for wd in t.split():
            tt=(cur+' '+wd).strip()
            if tw(tt,fs)>maxw: ls.append(cur);cur=wd
            else: cur=tt
        return ls+[cur]
    y=540
    for n,sense in ((1,defi),(2,sense2)):
        text(im,(X,y),f'{n}.',46,LB)
        for ln in wrap(sense,46,X-M-80): text(im,(X-60,y),ln,46,DEEP); y+=68
        y+=30
    y+=20; d.line([(M,y),(X,y)],fill=ICE,width=3); y+=50
    d.rectangle([X-8,y,X,y+140],fill=LB)
    text(im,(X-34,y+10),quote,50,NAVY)
    text(im,(X-34,y+90),ref,32,MID)
    y+=210
    text(im,(X,y),'ראו גם:',34,MID); text(im,(X-tw('ראו גם:',34)-16,y),see,34,BLUE)
    d.line([(M,1200),(X,1200)],fill=ICE,width=3)
    logo_blue(im,M,1222)
    text(im,(X,1262),'יום העברית, כ״א בטבת',28,MID,'rm')
    fn=f's{k+2}.jpg'; finish(im,HERE+'/'+fn,g=2); out.append(fn)
sh=Image.new('RGB',(5*270,338),WHITE)
for i,f in enumerate(out): sh.paste(Image.open(HERE+'/'+f).resize((270,338)),(i*270,0))
sh.save(HERE+'/all-slides.jpg',quality=90); print('ok')
