# Yesha | 4 template directions for Moshe to choose from (2026-12-28)
import os, sys, math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
W,H=1080,1350

# ---------- T1: big number + bar chart (real data, HPC 17.12.2026) ----------
def t1():
    im=bg_type(W,H,seed=31)
    logo(im); chip(im,M,M,'בנייה בהתיישבות')
    headline3d(im,(W-M,190),'3,028',250,depth=20)
    text(im,(W-M,470),'יחידות דיור אושרו לקידום ביהודה ושומרון',46,LB)
    text(im,(W-M,535),'מועצת התכנון העליונה, דצמבר 2026',30,ICE,alpha=0.75)
    rows=[('טלמון',1073),('הר גילה',560),('אפרת',512),('חיננית',284),('נעה, עמק דותן וגבע שומרון',90)]
    mx=1073; y=640; d=ImageDraw.Draw(im)
    for name,v in rows:
        text(im,(W-M,y),name,34,WHITE)
        bw=int((W-2*M-150)*v/mx); x1=W-M; x0=x1-bw
        shard(im,[(x0,y+52),(x1,y+52),(x1,y+78),(x0,y+78)],LB if v==mx else MID,1,shadow=False)
        text(im,(x0-16,y+46),f'{v:,}',36,WHITE,'ra' if False else 'la') if False else text(im,(x0-18,y+65),f'{v:,}',34,WHITE,'rm')
        y+=104
    text(im,(W-M,y+6),'בין היתר. 3 היישובים החדשים: 30 יחידות בכל אחד',28,ICE,alpha=0.8)
    shard(im,[(0,H-70),(W,H-86),(W,H),(0,H)],BLUE,1)
    text(im,(W-M,H-40),'מקורות: סרוגים, ערוץ 7, הארץ',24,ICE,'rm',alpha=0.85)
    finish(im,HERE+'/t1-big-number.jpg')

# ---------- T2: verse / quote over cinematic photo ----------
def t2():
    from PIL import Image
    im=grade_photo(Image.open(HERE+'/drone.jpg'),W,H,focus_y=0.5)
    put(im,vgrad(W,H,[(0,0.55),(0.3,0.35),(0.55,0.8),(1,0.97)]),DEEP)
    logo(im)
    # giant quote mark
    text(im,(W-M+10,420),'״',420,LB,alpha=0.9)
    lines=['עוֹד תִּטְּעִי כְרָמִים','בְּהָרֵי שֹׁמְרוֹן']
    y=690
    for ln in lines:
        headline3d(im,(W-M,y),ln,104,depth=10); y+=150
    shard(im,[(W-M-140,y+40),(W-M,y+40),(W-M,y+46),(W-M-140,y+46)],LB,1,shadow=False)
    text(im,(W-M,y+70),'ירמיהו לא, ד',40,LB)
    text(im,(M,H-70),'צילום: ארכיון',22,ICE,'ls',alpha=0.7)
    finish(im,HERE+'/t2-verse.jpg')

# ---------- T3: diagonal split photo / news update ----------
def t3():
    from PIL import Image
    im=Image.new('RGB',(W,H),DEEP)
    ph=grade_photo(Image.open(HERE+'/drone.jpg'),W,760,focus_y=0.5)
    m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(0,0),(W,0),(W,640),(0,760)],fill=255)
    full=Image.new('RGB',(W,H)); full.paste(ph,(0,0)); im.paste(full,(0,0),m)
    put(im,vgrad(W,H,[(0,0.45),(0.12,0),(1,0)]),DEEP)
    shard(im,[(0,760),(W,640),(W,654),(0,774)],LB,1)
    logo(im)
    # tag on the cut
    tag='עדכון'; tw_=tw(tag,44)+60
    shard(im,[(W-M-tw_,600),(W-M,590),(W-M,662),(W-M-tw_,672)],BLUE,1)
    text(im,(W-M-30,631),tag,44,WHITE,'rm')
    headline3d(im,(W-M,770),'כותרת הידיעה',110,depth=12)
    headline3d(im,(W-M,900),'בשתי שורות',110,depth=12,face_top=LB,face_bot=MID)
    text(im,(W-M,1070),'שורת פירוט קצרה ועניינית על מה שקרה,',38,ICE)
    text(im,(W-M,1120),'איפה ומתי. עד שתי שורות.',38,ICE)
    d=ImageDraw.Draw(im); d.line([(M,H-110),(W-M,H-110)],fill=NAVY,width=2)
    text(im,(W-M,H-86),'מועצת יש״ע  |  28.12.2026',26,LB)
    text(im,(M,H-86),'טקסט לדוגמה',26,ICE,'la',alpha=0.6)
    finish(im,HERE+'/t3-split-update.jpg')

# ---------- T4: condolence (ready template, dignified) ----------
def t4():
    im=Image.new('RGB',(W,H),(9,26,44))
    c,mm=glow(W,H,W/2,520,430,NAVY,0.9); im.paste(c,(0,0),mm)
    put(im,contours(W,H,seed=2,levels=16),WHITE,0.05)
    # candle
    cx,cy=W//2,520
    c,mm=glow(W,H,cx,cy-40,190,LB,0.55); im.paste(c,(0,0),mm)
    fl=Image.new('L',(W,H),0); ImageDraw.Draw(fl).ellipse([cx-22,cy-120,cx+22,cy-10],fill=255)
    fl=fl.filter(ImageFilter.GaussianBlur(4)); put(im,fl,ICE,1)
    core=Image.new('L',(W,H),0); ImageDraw.Draw(core).ellipse([cx-9,cy-70,cx+9,cy-20],fill=255); put(im,core.filter(ImageFilter.GaussianBlur(3)),WHITE,1)
    d=ImageDraw.Draw(im); d.rectangle([cx-34,cy,cx+34,cy+190],fill=(226,236,244)); d.line([(cx,cy-12),(cx,cy)],fill=(40,40,40),width=3)
    put(im,vgrad(W,H,[(0,0),(0.385,0),(0.53,0.6),(0.55,0.6)]).crop((0,0,W,H)),DEEP,0) 
    text(im,(W/2,200),'ברוך דיין האמת',58,LB,'mm')
    text(im,(W/2,820),'שם ושם משפחה הי״ד',86,WHITE,'mm')
    text(im,(W/2,905),'פרט מזהה קצר',40,ICE,'mm',alpha=0.85)
    d.line([(W/2-90,975),(W/2+90,975)],fill=LB,width=3)
    text(im,(W/2,1035),'מועצת יש״ע משתתפת בצער המשפחה',40,WHITE,'mm')
    text(im,(W/2,1090),'ומתפללת להחלמת הפצועים',40,WHITE,'mm')
    lg=Image.open(ROOT+'/clients/yesha/logo_white.png').convert('RGBA'); lw=130
    lg=lg.resize((lw,int(lg.height*lw/lg.width)),Image.LANCZOS); im.paste(lg,(W//2-lw//2,1170),lg)
    finish(im,HERE+'/t4-condolence.jpg',g=4)

for f in (t1,t2,t3,t4): f()
print('ok')
