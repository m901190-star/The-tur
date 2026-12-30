# Yesha | feed 4:5 | news: flock (~180 sheep) stolen from a farm in east Binyamin, per Binyamin council (29.12.26). Stripe look.
# No photo: archive flock footage had tents/people in frame that could be misread as the suspects.
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1350
im=bg_type(W,H,seed=73)
c,mm=glow(W,H,540,1000,500,NAVY,0.35); im.paste(c,(0,0),mm)
logo(im)
BY0,BY1=560,770
m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rectangle([0,BY0,W,BY1],fill=255); put(im,m,BLUE,0.88)
text(im,(W/2,BY0+66),'כ־180 כבשים נגנבו בלילה',66,WHITE,'mm')
text(im,(W/2,BY0+146),'מחווה במזרח בנימין',66,WHITE,'mm')
d=ImageDraw.Draw(im)
lab='טרור חקלאי'; fs=46; w_=tw(lab,fs); px,py=38,18
x0,x1=W/2-w_/2-px,W/2+w_/2+px; y1=BY0-12; y0=y1-fs-2*py
sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rectangle([x0,y0+8,x1,y1+8],fill=255); put(im,sh.filter(ImageFilter.GaussianBlur(10)),(0,0,0),0.35)
d.rectangle([x0,y0,x1,y1],fill=WHITE); text(im,(W/2,(y0+y1)/2),lab,fs,BLUE,'mm')
text(im,(W/2,850),'העדר אותר לאחר חיפושים של כוחות הביטחון והתושבים',34,WHITE,'mm')
text(im,(W/2,898),'חלק מהכבשים נמצאו שחוטים',34,WHITE,'mm')
text(im,(W/2,1010),'מתחילת השנה תועדו לפחות 24 אירועי גניבת עדרים ביהודה ושומרון',28,ICE,'mm',alpha=0.9)
text(im,(W-M,H-44),'מקור: מועצה אזורית בנימין, ארגון יו״ש ללא גבולות',22,ICE,'rm',alpha=0.75)
finish(im,HERE+'/post.jpg',g=3)
print('ok')
