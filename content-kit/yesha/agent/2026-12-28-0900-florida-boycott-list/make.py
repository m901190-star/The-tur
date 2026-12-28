# Yesha | news post | Florida sanctions countries boycotting settlement products — Signature system (TYPE) v3 with flags
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
W,H=1080,1350
im=bg_type(W,H,seed=11)
frame_marks(im); logo(im); chip(im,M,M,'מהעולם')
headline3d(im,(W-M,175),'פלורידה',172,depth=16)
text(im,(W-M,392),'מגיבה לחרם נגד ההתיישבות',60,LB)
text(im,(W-M,470),'ומטילה סנקציות על המדינות הבאות',44,WHITE)
shard(im,[(M,500),(M+150,492),(M+150,498),(M,506)],LB,0.9,shadow=False)
cards=[('ireland','אירלנד','חוק שאוסר יבוא','מההתיישבות'),
       ('netherlands','הולנד','צו שאוסר יבוא','מההתיישבות'),
       ('belgium','בלגיה','איסור יבוא וחסימת','מטוסי נשק לישראל')]
gap=22; cw=(W-2*M-2*gap)//3; y0,y1=560,1010
for i,(fk,c,a,b) in enumerate(cards):
    x1=W-M-i*(cw+gap); x0=x1-cw
    glass(im,(x0,y0,x1,y1),radius=26,tint=NAVY,tint_a=0.35)
    fl=waving_flag(fk,w=220,h=146,phase=0.6+i*0.9)
    im.paste(fl,(int((x0+x1)/2-fl.width/2),y0+18),fl)
    ImageDraw.Draw(im).line([(x1-30,y0+262),(x1-90,y0+262)],fill=LB,width=3)
    text(im,(x0+30,y0+246),'0'+str(i+1),30,LB,'la')
    text(im,(x1-30,y0+285),c,62,WHITE)
    text(im,(x1-30,y0+372),a,29,ICE,alpha=0.9)
    text(im,(x1-30,y0+410),b,29,ICE,alpha=0.9)
shard(im,[(M,1052),(W-M,1040),(W-M,1150),(M,1162)],BLUE,0.92)
shard(im,[(W-M-10,1040),(W-M,1040),(W-M,1150),(W-M-10,1150)],LB,1,shadow=False)
text(im,(W-M-40,1101),'המשמעות: קרן הפנסיה של פלורידה לא תשקיע בהן',36,WHITE,'rm')
footer(im,'מקור: ג׳רוזלם פוסט  27.12.26',y=H-118)
finish(im,HERE+'/post.jpg')
print('ok')
