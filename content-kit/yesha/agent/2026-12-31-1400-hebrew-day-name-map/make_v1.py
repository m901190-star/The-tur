# Yesha | feed 4:5 | Hebrew Language Day: typographic map of Judea & Samaria made only of community names (Hebrew).
import os, sys, random, math
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from geo_map import FEATS, rings, merc
from PIL import Image, ImageDraw, ImageFilter, ImageChops
W,H=1080,1350; SS=2
BIG=['מעלה אדומים','ביתר עילית','מודיעין עילית','אריאל','קריית ארבע','אפרת','גבעת זאב','חברון']
MID_=['אלון שבות','כפר עציון','תקוע','נוקדים','בית אל','עפרה','שילה','עלי','אלון מורה','יצהר','איתמר','ברכה','קדומים',
 'קרני שומרון','עמנואל','אלקנה','אורנית','שערי תקווה','קריית נטפים','ברקן','רבבה','טלמון','דולב','נריה','חשמונאים',
 'כוכב יעקב','פסגות','אדם','כוכב השחר','רימונים','כפר אדומים','נווה דניאל','אלעזר','בת עין','כרמי צור','מגדל עוז',
 'עתניאל','סוסיא','כרמל','מעון','שמעה','תלם','אדורה','נגוהות','בית חגי','חרמש','מבוא דותן','חומש','גנים','כדים',
 'שקד','ריחן','טל מנשה','חיננית','מגדלים','נחליאל','רחלים','אבני חפץ','סלעית','צופים','אלפי מנשה','עץ אפרים',
 'יקיר','פדואל','עלי זהב','בית אריה','נעלה','נילי','טלמונים','נווה צוף','עטרת','מבוא חורון','גבעון החדשה','בית חורון',
 'שבות רחל','מעלה לבונה','מעלה שומרון','הר ברכה','מחולה','שדמות מחולה','רועי','בקעות','חמרה','מכורה','ארגמן','משואה',
 'פצאל','תומר','גלגל','נתיב הגדוד','ייטב','נעמה','נערן','אלמוג','ורד יריחו','בית הערבה','קליה','מצפה שלם','אבנת',
 'מעלה אפרים','מצפה יריחו','מעלה מכמש','מעלה עמוס','אספר','מעלה חבר','פני חבר','קרית נטפים','ענתות','אלון','גבע בנימין',
 'אחיה','קידה','עדי עד','שבי שומרון','ענב','סנסנה','מצדות יהודה','אביגיל','מתצדות','בית יתיר','עשהאל','טנא עומרים',
 'כרמי צור','צוקים','מבואות יריחו','חלמיש','דניאל','קרני','עמיחי','גבעת הראל','שבות','מצפה כרמים']
NAMES=list(dict.fromkeys([n for n in MID_ if n not in ('מתצדות','קרני','שבות','דניאל')]))
# projection: West Bank ring
ring=[r for r in rings(FEATS['Palestine']) if max(p[0] for p in r)>35][0]
lon0,lon1,la0,la1=34.86,35.60,31.33,32.56
mx0,mx1=merc(la0),merc(la1)
MW=580; k=MW/math.radians(lon1-lon0); MH=(mx1-mx0)*k
OX,OY=410,(H-MH)/2+40
P=lambda lo,la:(OX+math.radians(lo-lon0)*k, OY+(mx1-merc(la))*k)
shape=Image.new('L',(W*SS,H*SS),0); ImageDraw.Draw(shape).polygon([(x*SS,y*SS) for x,y in (P(*p) for p in ring)],fill=255)
shape=shape.filter(ImageFilter.GaussianBlur(10*SS)).point(lambda v:255 if v>128 else 0)
inside=np.array(shape)>0
# background
im=bg_type(W,H,seed=88)
c,m=glow(W,H,610,720,560,BLUE,0.55); im.paste(c,(0,0),m)
sm=shape.resize((W,H),Image.LANCZOS)
put(im,sm.filter(ImageFilter.GaussianBlur(30)),LB,0.18)
put(im,ImageChops.subtract(sm.filter(ImageFilter.MaxFilter(5)),sm),LB,0.35)
# packing
occ=np.zeros((H*SS,W*SS),bool)
layer=Image.new('L',(W*SS,H*SS),0); layer_c=Image.new('RGB',(W*SS,H*SS),(0,0,0))
dl=ImageDraw.Draw(layer); dc=ImageDraw.Draw(layer_c)
random.seed(4)
ys,xs=np.nonzero(inside)
def place(n,fs,col,tries=4000):
    f=font(fs*SS)
    l,t,r,b=f.getbbox(n,direction='rtl',language='he')
    w,h=r-l+6*SS,b-t+4*SS
    for _ in range(tries):
        i=random.randrange(len(xs)); x,y=xs[i]-w//2,ys[i]-h//2
        if x<0 or y<0 or x+w>=W*SS or y+h>=H*SS: continue
        if not inside[y:y+h,x:x+w].all(): continue
        if occ[y:y+h,x:x+w].any(): continue
        occ[y:y+h,x:x+w]=True
        dc.text((x+3*SS-l,y+2*SS-t),n,font=f,fill=col,direction='rtl',language='he'); return True
    return False
GEO={'אריאל':(35.18,32.105,46),'מעלה אדומים':(35.30,31.775,40),'ביתר עילית':(35.12,31.70,36),'מודיעין עילית':(35.04,31.93,34),
 'קריית ארבע':(35.12,31.53,40),'אפרת':(35.15,31.655,34),'גבעת זאב':(35.17,31.86,30),'שילה':(35.29,32.055,30),'בית אל':(35.22,31.94,28),
 'קדומים':(35.16,32.21,26),'קרני שומרון':(35.10,32.17,24),'אלון מורה':(35.33,32.235,26),'תקוע':(35.24,31.64,28),'עפרה':(35.26,31.96,24),
 'עלי':(35.26,32.075,24),'כוכב יעקב':(35.25,31.88,20),'אלקנה':(35.03,32.11,22),'עמנואל':(35.13,32.16,20),'יצהר':(35.24,32.17,20),
 'איתמר':(35.31,32.17,20),'מחולה':(35.51,32.36,22),'מעלה אפרים':(35.40,32.08,22),'כפר עציון':(35.11,31.65,20),'עתניאל':(35.02,31.43,22),
 'סוסיא':(35.11,31.39,22),'חומש':(35.19,32.33,22),'טלמון':(35.13,31.94,20),'נוקדים':(35.25,31.63,18),'ורד יריחו':(35.42,31.82,20)}
def place_at(n,lo,la,fs,col):
    f=font(fs*SS); l,t,r,b=f.getbbox(n,direction='rtl',language='he'); w,h=r-l+6*SS,b-t+4*SS
    cx,cy=P(lo,la); cx*=SS; cy*=SS
    for dx,dy in [(0,0),(0,-h),(0,h),(-w//3,0),(w//3,0),(0,-2*h),(0,2*h)]:
        x,y=int(cx-w/2+dx),int(cy-h/2+dy)
        if occ[y:y+h,x:x+w].any(): continue
        occ[y:y+h,x:x+w]=True
        dc.text((x+3*SS-l,y+2*SS-t),n,font=f,fill=col,direction='rtl',language='he'); return True
    print('skip',n); return False
for n,(lo,la,fs) in sorted(GEO.items(),key=lambda kv:-kv[1][2]):
    place_at(n,lo,la,fs,WHITE if fs>=30 else (ICE if fs>=24 else LB))
random.shuffle(NAMES)
for n in [x for x in NAMES if x not in GEO]: place(n,random.choice([13,14,15]),MID,tries=600)
# second pass smaller fill (repeat names faintly) to make the shape read solid
for n in [x for x in NAMES if x not in GEO]*3: place(n,random.choice([11,12,13]),NAVY,tries=300)
lc=layer_c.resize((W,H),Image.LANCZOS)
mask=lc.convert('L').point(lambda v:min(255,v*4))
im.paste(lc,(0,0),mask)
logo(im)
# headline column (left side, outside the shape)
text(im,(M,150),'יום העברית',64,LB,'la')
text(im,(M,226),'המפה',92,WHITE,'la')
text(im,(M,322),'שכתובה',92,WHITE,'la')
text(im,(M,418),'בעברית',92,LB,'la')
text(im,(M,1170),'יהודה ושומרון,',34,ICE,'la')
text(im,(M,1214),'שם אחרי שם',34,ICE,'la')
text(im,(M,1280),'כ״א בטבת',26,MID,'la')
finish(im,HERE+'/post.jpg',g=3)
print('ok')
