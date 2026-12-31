# Yesha | feed 4:5 | Hebrew Language Day: typographic map of Judea & Samaria made only of community names.\n# v2: every name at its real coordinates (Wikidata, CC0), lightly nudged only to avoid overlap.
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
MW=600; k=MW/math.radians(lon1-lon0); MH=(mx1-mx0)*k
OX,OY=420,(H-MH)/2+20
P=lambda lo,la:(OX+math.radians(lo-lon0)*k, OY+(mx1-merc(la))*k)
shape=Image.new('L',(W*SS,H*SS),0); ImageDraw.Draw(shape).polygon([(x*SS,y*SS) for x,y in (P(*p) for p in ring)],fill=255)
shape=shape.filter(ImageFilter.GaussianBlur(10*SS)).point(lambda v:255 if v>128 else 0)
inside=np.array(shape)>0
# background
im=bg_type(W,H,seed=88)
c,m=glow(W,H,610,720,560,BLUE,0.55); im.paste(c,(0,0),m)
sm=shape.resize((W,H),Image.LANCZOS)
put(im,sm.filter(ImageFilter.GaussianBlur(30)),LB,0.18); put(im,sm,NAVY,0.45)
put(im,ImageChops.subtract(sm.filter(ImageFilter.MaxFilter(5)),sm),LB,0.35)
# placement: every name at its real coordinates (Wikidata, see settlements_wikidata.json)
import json
DATA=json.load(open(HERE+'/settlements_wikidata.json'))
T1={'מעלה אדומים','מודיעין עילית','ביתר עילית','אריאל','קריית ארבע'}
T2={'אפרת','גבעת זאב','אורנית','קרני שומרון','אלפי מנשה','אלקנה','בית אל','שילה','קדומים','עמנואל','הר אדר','אלון שבות','כוכב יעקב','עפרה','תקוע','אלון מורה','קריית נטפים','בית אריה'}
T3={'יצהר','איתמר','עלי','טלמון','מחולה','מעלה אפרים','כפר עציון','עתניאל','סוסיא','חומש','ברקן','מבוא דותן','חיננית','שבי שומרון','נוקדים','פסגות','כפר אדומים','ורד יריחו','מעלה מכמש','גבע בנימין','חשמונאים','רבבה','מגדלים','בקעות','נעמה','אלעזר','כרמי צור','בת עין','מעלה עמוס','כרמל','מעון','עמיחי','שבות רחל','כוכב השחר','רימונים','דולב','נריה','חרמש','ריחן','שקד','טל מנשה','צופים','מעלה לבונה'}
occ=np.zeros((H*SS,W*SS),bool)
layer_c=Image.new('RGB',(W*SS,H*SS),(0,0,0)); dc=ImageDraw.Draw(layer_c)
def place_at(n,lo,la,fs,col,dot=True):
    for size in (fs,int(fs*0.85),int(fs*0.72),int(fs*0.62)):
        f=font(size*SS); l,t,r,b=f.getbbox(n,direction='rtl',language='he'); w,h=r-l+4*SS,b-t+2*SS
        cx,cy=P(lo,la); cx*=SS; cy*=SS
        for dx,dy in [(0,0),(0,-h*0.6),(0,h*0.6),(-w*0.3,0),(w*0.3,0),(-w*0.3,-h*0.6),(w*0.3,h*0.6),(w*0.3,-h*0.6),(-w*0.3,h*0.6),(0,-h*1.1),(0,h*1.1)]:
            x,y=int(cx-w/2+dx),int(cy-h/2+dy)
            if x<0 or y<0 or x+w>=W*SS or y+h>=H*SS: continue
            if occ[y:y+h,x:x+w].any(): continue
            occ[y:y+h,x:x+w]=True
            dc.text((x+2*SS-l,y+1*SS-t),n,font=f,fill=col,direction='rtl',language='he'); return True
    print('skip',n); return False
tier=lambda n:0 if n in T1 else 1 if n in T2 else 2 if n in T3 else 3
for n,la,lo in sorted(DATA,key=lambda r:tier(r[0])):
    t=tier(n)
    fs,col=[(34,WHITE),(23,WHITE),(17,ICE),(13,LB)][t]
    place_at(n,lo,la,fs,col)
lc=layer_c.resize((W,H),Image.LANCZOS)
mask=lc.convert('L').point(lambda v:min(255,v*3))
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
