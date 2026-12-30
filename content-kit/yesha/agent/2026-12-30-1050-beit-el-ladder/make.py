# Yesha | feed 4:5 | evergreen: Beit El, Jacob's dream (Gen 28:12,19). Pure graphic: ladder of light rising into a glow. No photo.
import os, sys, math
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image, ImageDraw, ImageFilter, ImageChops
W,H=1080,1350
# sky gradient: deep at bottom -> mid blue -> light glow at top centre
y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None,:]
def hexrgb(c): return np.array(c,dtype=float)
top,mid,bot=hexrgb(LB),hexrgb(BLUE),hexrgb(DEEP)
t=np.clip(y,0,1)
col=np.where(t[...,None]<0.45, top+(mid-top)*(t[...,None]/0.45), mid+(bot-mid)*((t[...,None]-0.45)/0.55))
col=np.broadcast_to(col,(H,W,3)).copy()
r=np.sqrt(((x-0.5)*1.2)**2+((y-0.06)*1.0)**2); g=np.clip(1-r/0.55,0,1)**2
col=col+(255-col)*g[...,None]*0.85
im=Image.fromarray(col.clip(0,255).astype('uint8'))
# hills silhouette
hl=Image.new('L',(W,H),0); d=ImageDraw.Draw(hl)
pts=[(0,1040)]+[(xx,1040-40*math.sin(xx/170)-25*math.sin(xx/63+1)) for xx in range(0,W+10,10)]+[(W,H),(0,H)]
d.polygon(pts,fill=255); put(im,hl,DEEP,1)
hl2=Image.new('L',(W,H),0); pts=[(0,1100)]+[(xx,1100-30*math.sin(xx/120+2)-18*math.sin(xx/47)) for xx in range(0,W+10,10)]+[(W,H),(0,H)]
ImageDraw.Draw(hl2).polygon(pts,fill=255); put(im,hl2,NAVY,0.8)
# ladder in perspective: base wide at (540,1060), top narrow near glow (540,120)
lad=Image.new('L',(W,H),0); ld=ImageDraw.Draw(lad)
bx,by,tx,ty=540,1070,540,110; bw,twd=230,26
def at(s):  # s 0 base ->1 top
    yy=by+(ty-by)*(1-(1-s)**1.6); ww=bw+(twd-bw)*s; return yy,ww
for side in (-1,1):
    pts=[ (bx+side*at(s)[1]/2, at(s)[0]) for s in np.linspace(0,1,60)]
    ld.line(pts,fill=255,width=7)
n=16
for i in range(1,n):
    s=i/n; yy,ww=at(s)
    ld.line([(bx-ww/2,yy),(bx+ww/2,yy)],fill=255,width=max(2,int(7*(1-s))+1))
put(im,lad.filter(ImageFilter.GaussianBlur(14)),WHITE,0.55)
put(im,lad,WHITE,0.95)
# fade ladder into the glow at top
fade=vgrad(W,H,[(0,1),(0.2,0),(1,0)]); put(im,ImageChops.multiply(lad,fade),WHITE,0.0)
logo(im)
# text block bottom
text(im,(W-M,1150),'בית אל',96,WHITE)
text(im,(W-M,1150-0),'',10,WHITE)
text(im,(M,1185),'"והנה סלם מצב ארצה',34,ICE,'la')
text(im,(M,1232),'וראשו מגיע השמימה"',34,ICE,'la')
text(im,(M,1280),'בראשית כח, יב',24,LB,'la')
text(im,(W-M,1262),'המקום שבו חלם יעקב אבינו',36,LB)
finish(im,HERE+'/post.jpg',g=4)
print('ok')
