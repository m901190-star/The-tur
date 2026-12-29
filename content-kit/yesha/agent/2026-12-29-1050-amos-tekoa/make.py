# Yesha | feed 4:5 | evergreen: Amos the prophet, shepherd from Tekoa (east Gush Etzion). Light editorial layout.
# Photo: still from Moshe's own Judean Desert footage (IMG_4197).
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1350
im=Image.new('RGB',(W,H),ICE)
# photo: top, slanted bottom edge
ph=Image.open(HERE+'/photo.png').convert('RGB').crop((0,560,1080,1420))
ph=ImageEnhance.Contrast(ph).enhance(1.08) if 'ImageEnhance' in dir() else ph
PB_L,PB_R=820,730
pm=Image.new('L',(W,H),0); ImageDraw.Draw(pm).polygon([(0,0),(W,0),(W,PB_R),(0,PB_L)],fill=255)
canvas=Image.new('RGB',(W,H)); canvas.paste(ph,(0,0)); im.paste(canvas,(0,0),pm)
# top shade for logo


# blue accent line along the cut
al=Image.new('L',(W,H),0); ImageDraw.Draw(al).polygon([(0,PB_L),(W,PB_R),(W,PB_R+12),(0,PB_L+12)],fill=255)
put(im,al,LB,1)
# chapter tag on the photo
d=ImageDraw.Draw(im)
lab='עמוס א, א'; fs=34; w_=tw(lab,fs)
x1=W-M; x0=x1-w_-48; y1=PB_R-40; y0=y1-fs-30
d.rectangle([x0,y0,x1,y1],fill=WHITE); text(im,((x0+x1)/2,(y0+y1)/2),lab,fs,BLUE,'mm')
# text panel
text(im,(W-M,880),'עמוס הנביא',92,NAVY)
text(im,(W-M,985),'רעה צאן בתקוע',92,BLUE)
text(im,(W-M,1112),'"דברי עמוס אשר היה בנקדים מתקוע"',40,DEEP)
text(im,(W-M,1168),'היום תקוע היא יישוב במזרח גוש עציון, על שפת מדבר יהודה',30,DEEP,alpha=0.8)
# footer
d.line([(M,1238),(W-M,1238)],fill=MID,width=2)
lg=Image.open(ROOT+'/clients/yesha/logo.png').convert('RGBA'); lw=100
lg=lg.resize((lw,int(lg.height*lw/lg.width)),Image.LANCZOS); im.paste(lg,(M,1252),lg)
text(im,(W-M,1290),'צילום: מדבר יהודה',24,DEEP,'rm',alpha=0.6)
finish(im,HERE+'/post.jpg',g=3)
print('ok')
