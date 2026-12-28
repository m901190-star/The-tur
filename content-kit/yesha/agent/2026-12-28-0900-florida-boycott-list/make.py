# Yesha | news post | Florida boycott list — Signature system (TYPE variant)
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
W,H=1080,1350
im=bg_type(W,H,seed=11)
frame_marks(im)
logo(im)
chip(im,M,M,'מהעולם')
headline3d(im,(W-M,215),'פלורידה',178,depth=16)
text(im,(W-M,440),'מגיבה לחרם על מוצרי ההתיישבות',54,LB)
# light shard accent
shard(im,[(M,520),(M+300,508),(M+300,514),(M,526)],LB,0.9,shadow=False)
# three glass cards
cards=[('אירלנד','חוק שאוסר יבוא','מההתיישבות'),('הולנד','צו שאוסר יבוא','מההתיישבות'),('בלגיה','איסור יבוא וחסימת','מטוסי נשק לישראל')]
gap=22; cw=(W-2*M-2*gap)//3; y0,y1=578,905
for i,(c,a,b) in enumerate(cards):
    x1=W-M-i*(cw+gap); x0=x1-cw
    glass(im,(x0,y0,x1,y1),radius=26,tint=NAVY,tint_a=0.35)
    text(im,(x1-30,y0+26),'0'+str(i+1),40,LB)
    ImageDraw.Draw(im).line([(x1-30,y0+88),(x1-90,y0+88)],fill=LB,width=3)
    text(im,(x1-30,y0+118),c,64,WHITE)
    text(im,(x1-30,y0+214),a,30,ICE,alpha=0.9)
    text(im,(x1-30,y0+256),b,30,ICE,alpha=0.9)
# statement block
shard(im,[(M,955),(W-M,940),(W-M,1120),(M,1135)],BLUE,0.92)
shard(im,[(W-M-10,940),(W-M,940),(W-M,1120),(W-M-10,1120)],LB,1,shadow=False)
text(im,(W-M-40,972),'נוספו לרשימת המחרימים של מדינת פלורידה',44,WHITE)
text(im,(W-M-40,1042),'קרן הפנסיה של פלורידה לא תשקיע בהן',44,ICE)
footer(im,'מקור: ג׳רוזלם פוסט  27.12.26')
finish(im,HERE+'/post.jpg')
print('ok')
