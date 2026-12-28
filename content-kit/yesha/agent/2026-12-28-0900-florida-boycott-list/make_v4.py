# Yesha | news post | Florida sanctions — v4: map infographic (Florida outline -> light arcs -> waving flags). No corner marks.
import os, sys, math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
W,H=1080,1350
im=bg_type(W,H,seed=23)
c,m=glow(W,H,230,860,520,MID,0.55); im.paste(c,(0,0),m)
logo(im); chip(im,M,M,'מהעולם')

# headline
headline3d(im,(W-M,170),'פלורידה',178,depth=16)
text(im,(W-M,392),'מגיבה לחרם נגד ההתיישבות',58,LB)
text(im,(W-M,468),'ומטילה סנקציות על המדינות הבאות',42,WHITE)

# Florida outline (approx. lon/lat), projected
FL=[(-87.6,31.0),(-85.0,31.0),(-84.9,30.7),(-82.2,30.57),(-82.0,30.8),(-81.45,30.7),(-81.4,30.4),(-81.3,29.9),(-81.0,29.2),
    (-80.6,28.5),(-80.5,28.0),(-80.2,27.2),(-80.05,26.6),(-80.1,25.9),(-80.3,25.4),(-80.5,25.2),(-80.9,25.15),(-81.1,25.3),
    (-81.35,25.8),(-81.75,26.1),(-82.0,26.5),(-82.2,26.9),(-82.6,27.4),(-82.8,27.9),(-82.65,28.4),(-82.75,29.0),(-83.1,29.3),
    (-83.6,29.9),(-84.0,30.1),(-84.4,30.0),(-85.0,29.65),(-85.4,29.75),(-85.4,30.0),(-86.0,30.35),(-86.5,30.4),(-87.2,30.35),
    (-87.5,30.3),(-87.4,30.6)]
S=50; X0,Y0=62,640
proj=lambda lo,la:(X0+(lo+87.7)*S*0.87, Y0+(31.1-la)*S)
pts=[proj(*p) for p in FL]
mask=Image.new('L',(W,H),0); ImageDraw.Draw(mask).polygon(pts,fill=255)
put(im,mask.filter(ImageFilter.GaussianBlur(28)),LB,0.55)            # outer glow
grad=Image.new('RGB',(W,H),LB); grad.paste(BLUE,(0,0),vgrad(W,H,[(0,0),(0.47,0),(0.80,1),(1,1)]))
im.paste(grad,(0,0),mask)
put(im,contours(W,H,seed=5,levels=40),WHITE,0.0)
edge=ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(5)),mask)
put(im,edge,WHITE,0.9)
# pin on Florida
px,py=proj(-81.4,28.5)
d=ImageDraw.Draw(im)
for r,a in [(26,0.18),(16,0.35)]:
    mm=Image.new('L',(W,H),0); ImageDraw.Draw(mm).ellipse([px-r,py-r,px+r,py+r],fill=255); put(im,mm,WHITE,a)
d.ellipse([px-7,py-7,px+7,py+7],fill=WHITE)
fx,fy=proj(-83.3,27.0)

# rows: flag + name + reason
rows=[('ireland','אירלנד','חוק שאוסר יבוא','מההתיישבות'),
      ('netherlands','הולנד','צו שאוסר יבוא','מההתיישבות'),
      ('belgium','בלגיה','איסור יבוא וחסימת','מטוסי נשק לישראל')]
arcs=Image.new('L',(W,H),0); ad=ImageDraw.Draw(arcs)
FX0=486; ry=[580,770,960]
for i,(fk,name,a,b) in enumerate(rows):
    y=ry[i]
    fl=waving_flag(fk,w=176,h=118,amp=7,phase=0.4+i*1.1)
    im.paste(fl,(FX0-38,y-20),fl)
    tx,ty=FX0-38+40, y+60                     # flag's left middle
    # quadratic arc from pin to flag
    cx,cy=(px+tx)/2, min(py,ty)-140+i*40
    prev=None
    for k in range(0,101):
        t=k/100; x=(1-t)**2*px+2*(1-t)*t*cx+t**2*tx; yy=(1-t)**2*py+2*(1-t)*t*cy+t**2*ty
        if prev and (k//3)%2==0: ad.line([prev,(x,yy)],fill=255,width=3)
        prev=(x,yy)
    text(im,(W-M,y+2),name,58,WHITE)
    text(im,(W-M,y+80),a,28,ICE,alpha=0.85)
    text(im,(W-M,y+116),b,28,ICE,alpha=0.85)
    if i<2: d.line([(FX0+170,y+172),(W-M,y+172)],fill=NAVY,width=2)
put(im,arcs.filter(ImageFilter.GaussianBlur(5)),LB,0.9)
put(im,arcs,WHITE,0.85)

# bottom band, full bleed
shard(im,[(0,1185),(W,1160),(W,H),(0,H)],BLUE,1.0)
shard(im,[(0,1185),(W,1160),(W,1168),(0,1193)],LB,1.0,shadow=False)
text(im,(W-M,1218),'המשמעות: קרן הפנסיה של פלורידה לא תשקיע בהן',40,WHITE)
text(im,(W-M,1286),'מקור: ג׳רוזלם פוסט, 27.12.2026',24,ICE,alpha=0.75)
finish(im,HERE+'/post.jpg',g=5)
print('ok')
