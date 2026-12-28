# Yesha | news post | Florida sanctions — v5: two map lenses (Florida / Europe) joined by one light arc; countries filled with flags.
import os, sys, math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from geo_map import view, mask as gmask, outline as gout
W,H=1080,1350
im=bg_type(W,H,seed=23)

# faint world behind (Atlantic), between headline and reasons
BP=view(-105,40,38,W/2,800,W*1.05)
world=gmask(None,BP,(W,H),ss=2)
fade=vgrad(W,H,[(0,0),(0.40,0),(0.50,1),(0.74,1),(0.80,0),(1,0)])
put(im,ImageChops.multiply(world,fade),NAVY,0.55)
put(im,ImageChops.multiply(gout(world,3),fade),LB,0.18)

def lens(cx,cy,r,P,highlight,flags=None,glow_hl=True):
    L=Image.new('RGB',(W,H),DEEP)
    c,m=glow(W,H,cx,cy-r*0.3,r*1.3,NAVY,1.0); L.paste(c,(0,0),m)
    put(L,contours(W,H,seed=cx%17,levels=30),LB,0.07)
    land=gmask(None,P,(W,H),exclude=tuple(highlight))
    put(L,land,(30,72,112),1); put(L,gout(land,3),LB,0.5)
    info={}
    for n in highlight:
        cm=gmask([n],P,(W,H))
        if flags and n in flags:
            kind,cols=flags[n]; x0,y0,x1,y1=cm.getbbox()
            f=Image.new('RGB',(W,H)); fd=ImageDraw.Draw(f)
            for i,cc in enumerate(cols):
                if kind=='v': fd.rectangle([x0+i*(x1-x0)/3,y0,x0+(i+1)*(x1-x0)/3,y1],fill=cc)
                else: fd.rectangle([x0,y0+i*(y1-y0)/3,x1,y0+(i+1)*(y1-y0)/3],fill=cc)
            a=np.asarray(f,float); xs=np.arange(W); ys=np.arange(H)
            sh=1+0.13*np.sin(xs/30.0)[None,:]+0.06*np.cos(ys/22.0)[:,None]
            f=Image.fromarray(np.clip(a*sh[...,None],0,255).astype('uint8'))
            put(L,ImageChops.offset(cm,6,10).filter(ImageFilter.GaussianBlur(9)),(0,0,0),0.7)
            L.paste(f,(0,0),cm)
        else:
            if glow_hl: put(L,cm.filter(ImageFilter.GaussianBlur(18)),LB,0.9)
            put(L,cm,LB,1)
        put(L,gout(cm,3),WHITE,1)
        info[n]=cm.getbbox()
    cm=Image.new('L',(W,H),0); ImageDraw.Draw(cm).ellipse([cx-r,cy-r,cx+r,cy+r],fill=255)
    put(im,ImageChops.offset(cm,0,20).filter(ImageFilter.GaussianBlur(28)),(0,0,0),0.65)
    im.paste(L,(0,0),cm)
    for rr,w,col,a in [(r,6,LB,1),(r+14,2,WHITE,0.35)]:
        rg=Image.new('L',(W,H),0); ImageDraw.Draw(rg).ellipse([cx-rr,cy-rr,cx+rr,cy+rr],outline=255,width=w); put(im,rg,col,a)
    return info

# Florida lens (left). Florida = USA polygon clipped to peninsula box.
FCX,FCY,FR=250,800,176
FP=view(-90.0,-77.0,28.2,FCX,FCY,2*FR)
L=Image.new('RGB',(W,H),DEEP)
c,m=glow(W,H,FCX,FCY-60,FR*1.3,NAVY,1.0); L.paste(c,(0,0),m)
put(L,contours(W,H,seed=3,levels=30),LB,0.07)
land=gmask(None,FP,(W,H)); put(L,land,(30,72,112),1); put(L,gout(land,3),LB,0.5)
usa=gmask(['United States of America'],FP,(W,H))
box=Image.new('L',(W,H),0); bx0,by0=FP(-87.6,31.0); bx1,by1=FP(-79.0,24.3); ImageDraw.Draw(box).rectangle([bx0,by0,bx1,by1],fill=255)
fl=ImageChops.multiply(usa,box)
put(L,fl.filter(ImageFilter.GaussianBlur(20)),LB,1); put(L,fl,LB,1); put(L,gout(fl,3),WHITE,1)
cm=Image.new('L',(W,H),0); ImageDraw.Draw(cm).ellipse([FCX-FR,FCY-FR,FCX+FR,FCY+FR],fill=255)
put(im,ImageChops.offset(cm,0,20).filter(ImageFilter.GaussianBlur(28)),(0,0,0),0.65)
im.paste(L,(0,0),cm)
for rr,w,col,a in [(FR,6,LB,1),(FR+14,2,WHITE,0.35)]:
    rg=Image.new('L',(W,H),0); ImageDraw.Draw(rg).ellipse([FCX-rr,FCY-rr,FCX+rr,FCY+rr],outline=255,width=w); put(im,rg,col,a)

# Europe lens (right)
ECX,ECY,ER=760,800,236
EP=view(-11.5,10.5,52.4,ECX,ECY,2*ER)
FLAGC={'Ireland':('v',[(22,155,96),(255,255,255),(255,136,62)]),
       'Netherlands':('h',[(174,28,40),(255,255,255),(33,70,139)]),
       'Belgium':('v',[(20,20,20),(253,218,36),(239,51,64)])}
info=lens(ECX,ECY,ER,EP,list(FLAGC),FLAGC)

# labels
def label(x,y,s,size=34,anc='mm'):
    put(im,text_mask((W,H),(x+2,y+3),s,size,anc).filter(ImageFilter.GaussianBlur(4)),(0,0,0),0.9)
    text(im,(x,y),s,size,WHITE,anc)
label(FCX-70,FCY+FR-62,'פלורידה',34)
b=info['Ireland']; label((b[0]+b[2])/2,b[3]+28,'אירלנד',32)
b=info['Netherlands']; label(b[2]+8,b[1]-6,'הולנד',32,'rb')
b=info['Belgium']; label((b[0]+b[2])/2-10,b[3]+28,'בלגיה',32)

# one light arc between the lenses (over the Atlantic)
p0=(FCX+FR*0.55,FCY-FR*0.83); p1=(ECX-ER*0.62,ECY-ER*0.78); pc=((p0[0]+p1[0])/2,p0[1]-190)
arc=Image.new('L',(W,H),0); ad=ImageDraw.Draw(arc); prev=None
for s in range(0,161):
    t=s/160; x=(1-t)**2*p0[0]+2*(1-t)*t*pc[0]+t**2*p1[0]; y=(1-t)**2*p0[1]+2*(1-t)*t*pc[1]+t**2*p1[1]
    if prev and (s//4)%2==0: ad.line([prev,(x,y)],fill=255,width=4)
    prev=(x,y)
# arrow head at p1
ang=math.atan2(p1[1]-prev[1],p1[0]-prev[0]) if False else math.atan2(p1[1]-pc[1],p1[0]-pc[0])
ah=[(p1[0]+12*math.cos(ang),p1[1]+12*math.sin(ang)),(p1[0]+16*math.cos(ang+2.5),p1[1]+16*math.sin(ang+2.5)),(p1[0]+16*math.cos(ang-2.5),p1[1]+16*math.sin(ang-2.5))]
ad.polygon(ah,fill=255)
for p in (p0,):
    ad.ellipse([p[0]-8,p[1]-8,p[0]+8,p[1]+8],fill=255)
put(im,arc.filter(ImageFilter.GaussianBlur(8)),LB,1); put(im,arc,WHITE,1)

# headline
logo(im); chip(im,M,M,'מהעולם')
headline3d(im,(W-M,178),'פלורידה מגיבה לחרם',100,depth=11)
headline3d(im,(W-M,296),'נגד ההתיישבות',100,depth=11)
text(im,(W-M,432),'ומטילה סנקציות על המדינות הבאות',46,LB)

# reasons
rows=[('אירלנד','חוק שאוסר יבוא','מההתיישבות'),('הולנד','צו שאוסר יבוא','מההתיישבות'),('בלגיה','איסור יבוא וחסימת','מטוסי נשק לישראל')]
cw=(W-2*M)//3
for i,(a,b2,c2) in enumerate(rows):
    x1=W-M-i*cw
    text(im,(x1,1078),a,36,LB)
    text(im,(x1,1124),b2,25,ICE,alpha=0.85)
    text(im,(x1,1156),c2,25,ICE,alpha=0.85)
    if i: ImageDraw.Draw(im).line([(x1+16,1084),(x1+16,1184)],fill=NAVY,width=2)
shard(im,[(0,1238),(W,1220),(W,H),(0,H)],BLUE,1.0)
shard(im,[(0,1238),(W,1220),(W,1227),(0,1245)],LB,1.0,shadow=False)
text(im,(W-M,1266),'המשמעות: קרן הפנסיה של פלורידה לא תשקיע בהן',38,WHITE)
text(im,(W-M,1318),'מקור: ג׳רוזלם פוסט, 27.12.2026',22,ICE,'rm',alpha=0.75)
finish(im,HERE+'/post.jpg',g=5)
print('ok')
