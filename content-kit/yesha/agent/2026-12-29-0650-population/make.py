# Yesha | data post | J&S population (Yesha Council annual report, as of Jan 2026) — ring + bars + growth chips
import os, sys, math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
W,H=1080,1350
im=bg_type(W,H,seed=41)
c,m=glow(W,H,320,660,420,MID,0.45); im.paste(c,(0,0),m)
logo(im)
headline3d(im,(W-M,178),'ההתיישבות ממשיכה',96,depth=11)
headline3d(im,(W-M,290),'לצמוח',96,depth=11,face_top=LB,face_bot=MID)
text(im,(W-M,420),'נתוני האוכלוסייה ביהודה ושומרון, נכון לינואר 2026',34,ICE,alpha=0.85)

# ring: share of Israel's population
cx,cy,r,th=318,760,222,40
ring=Image.new('L',(W,H),0); ImageDraw.Draw(ring).ellipse([cx-r,cy-r,cx+r,cy+r],outline=255,width=th)
put(im,ImageChops.offset(ring,0,14).filter(ImageFilter.GaussianBlur(18)),(0,0,0),0.5)
put(im,ring,NAVY,1)
# tick marks
tk=Image.new('L',(W,H),0); td=ImageDraw.Draw(tk)
for a in range(0,360,6):
    t=math.radians(a-90); r1=r+18; r2=r+26 if a%30 else r+34
    td.line([(cx+r1*math.cos(t),cy+r1*math.sin(t)),(cx+r2*math.cos(t),cy+r2*math.sin(t))],fill=255,width=2)
put(im,tk,LB,0.35)
arc=Image.new('L',(W,H),0); ImageDraw.Draw(arc).arc([cx-r,cy-r,cx+r,cy+r],-90,-90+360*0.0525,fill=255,width=th)
put(im,arc.filter(ImageFilter.GaussianBlur(14)),LB,1); put(im,arc,LB,1)
headline3d(im,(cx,cy-60),'540,327',86,depth=8,anchor='mm',shadow=False)
text(im,(cx,cy+18),'תושבים בכ־150 יישובים',32,WHITE,'mm')
shard(im,[(cx-158,cy+62),(cx+158,cy+56),(cx+158,cy+108),(cx-158,cy+114)],BLUE,1,shadow=False)
text(im,(cx,cy+85),'5.25% מאוכלוסיית ישראל',26,WHITE,'mm')

# bars: growth rate 2025
bx1=W-M; text(im,(bx1,556),'קצב הצמיחה ב־2025',34,WHITE)
base=1000; hmax=330
for i,(lab,v) in enumerate([('יהודה ושומרון',2.01),('כלל ישראל',1.1)]):
    x1=bx1-20-i*190; x0=x1-130; h=int(hmax*v/2.01)
    col=LB if i==0 else MID
    shard(im,[(x0,base-h),(x1,base-h-12),(x1,base),(x0,base)],col,1.0 if i==0 else 0.55)
    text(im,((x0+x1)/2,base-h-40),f'{v}%',44 if i==0 else 38,WHITE,'mm')
    text(im,((x0+x1)/2,base+30),lab,26,ICE,'mm',alpha=0.85)
ImageDraw.Draw(im).line([(bx1-410,base),(bx1,base)],fill=LB,width=2)

# growth chips
text(im,(W-M,1072),'היישובים שצמחו הכי מהר ב־2025',30,LB)
chips=[('נחליאל','24.6%'),('מגדלים','15.8%'),('תלם','12.6%'),('קריית נטפים','12.3%')]
gap=16; cw=(W-2*M-3*gap)//4
for i,(n,p) in enumerate(chips):
    x1=W-M-i*(cw+gap); x0=x1-cw
    glass(im,(x0,1112,x1,1210),radius=18,tint=NAVY,tint_a=0.35)
    text(im,((x0+x1)/2,1146),p,38,WHITE,'mm')
    text(im,((x0+x1)/2,1186),n,24,ICE,'mm',alpha=0.85)

shard(im,[(0,1252),(W,1236),(W,H),(0,H)],BLUE,1.0)
shard(im,[(0,1252),(W,1236),(W,1243),(0,1259)],LB,1.0,shadow=False)
text(im,(W-M,1280),'בעשור האחרון: 134,683 תושבים נוספים, עלייה של כ־33%',34,WHITE)
text(im,(W-M,1326),'מקור: דו״ח האוכלוסייה השנתי של מועצת יש״ע',22,ICE,'rm',alpha=0.75)
finish(im,HERE+'/post.jpg',g=5)
print('ok')
