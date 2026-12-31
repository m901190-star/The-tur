# Yesha | feed 4:5 | evergreen history: the Lone Oak of Gush Etzion (1948-1967). Light poster: tree silhouette, sun disc.
import os, sys, math, random
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1350
im=Image.new('RGB',(W,H),ICE)
# soft vertical light: white at top
put(im,vgrad(W,H,[(0,0.9),(0.55,0),(1,0)]),WHITE)
# sun disc behind tree
sun=Image.new('L',(W,H),0); ImageDraw.Draw(sun).ellipse([300,250,780,730],fill=255)
put(im,sun.filter(ImageFilter.GaussianBlur(40)),LB,0.25); put(im,sun,LB,0.55)
# hills
def hill(base,amp,f,ph,col,a):
    m=Image.new('L',(W,H),0); pts=[(0,H)]+[(x,base-amp*math.sin(x/f+ph)-amp*0.4*math.sin(x/(f*0.37)+2*ph)) for x in range(0,W+8,8)]+[(W,H)]
    ImageDraw.Draw(m).polygon(pts,fill=255); put(im,m,col,a)
hill(800,22,210,0.6,MID,0.45)
# tree: trunk + canopy blobs, centred on a knoll
random.seed(7)
t=Image.new('L',(W,H),0); d=ImageDraw.Draw(t)
cx,base=540,830
d.polygon([(cx-26,base),(cx+26,base),(cx+12,base-170),(cx-12,base-170)],fill=255)
for bx,by,w in [(-70,-230,10),(70,-240,10),(0,-280,12),(-120,-300,8),(120,-310,8)]:
    d.line([(cx,base-160),(cx+bx,base+by)],fill=255,width=w)
for _ in range(85):
    a=random.uniform(0,2*math.pi); r=random.uniform(0,1)**0.6
    x=cx+math.cos(a)*r*230; y=base-330+math.sin(a)*r*120
    s=random.uniform(38,72); d.ellipse([x-s,y-s*0.8,x+s,y+s*0.8],fill=255)
put(im,t,NAVY,1)
hill(870,30,170,2.1,NAVY,1)
hill(930,18,120,4.0,DEEP,1)
# text on the dark ground
put(im,vgrad(W,H,[(0,0),(0.7,0),(1,0.3)]),DEEP)
text(im,(W-M,980),'האלון הבודד',100,WHITE)
text(im,(W-M,1105),'19 שנה הביטו ילדי גוש עציון אל העץ מרחוק',34,ICE)
text(im,(W-M,1152),'ב־1967 חזרו הביתה, והקימו מחדש את כפר עציון',34,LB)
d2=ImageDraw.Draw(im); d2.line([(M,1222),(W-M,1222)],fill=MID,width=2)
lg=Image.open(ROOT+'/clients/yesha/logo_white.png').convert('RGBA'); lw=100
lg=lg.resize((lw,int(lg.height*lw/lg.width)),Image.LANCZOS); im.paste(lg,(M,1238),lg)
text(im,(W-M,1290),'גוש עציון',30,WHITE,'rm',alpha=0.85)
finish(im,HERE+'/post.jpg',g=3)
print('ok')
