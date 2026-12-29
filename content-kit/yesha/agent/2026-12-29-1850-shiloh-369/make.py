# Yesha | feed 4:5 | evergreen history: the Mishkan stood at Shiloh 369 years (Zevachim 118b). Map locator + big number.
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from geo_map import view, mask, outline
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1350
im=bg_type(W,H,seed=57)
c,m=glow(W,H,300,760,380,BLUE,0.55); im.paste(c,(0,0),m)
logo(im)
# land silhouette (one shape, no internal borders), left side
P=view(33.6,36.6,31.4,230,830,420)
land=mask(['Israel','Palestine'],P,(W,H))
sh=ImageChops.offset(land,0,16).filter(ImageFilter.GaussianBlur(16)); put(im,sh,(0,0,0),0.45)
put(im,land,NAVY,1)
put(im,outline(land,5),LB,0.9)
# neighbours faint

# Shiloh dot
sx,sy=P(35.2895,32.0553)
for r,a in [(46,0.18),(30,0.3)]:
    g=Image.new('L',(W,H),0); ImageDraw.Draw(g).ellipse([sx-r,sy-r,sx+r,sy+r],fill=255); put(im,g.filter(ImageFilter.GaussianBlur(8)),LB,a)
d=ImageDraw.Draw(im); d.ellipse([sx-11,sy-11,sx+11,sy+11],fill=WHITE,outline=LB,width=4)
d.line([(sx-14,sy),(sx-90,sy)],fill=WHITE,width=3)
glass(im,(sx-230,sy-34,sx-96,sy+34),radius=12,tint=NAVY,tint_a=0.6); text(im,(sx-163,sy),'שילה',36,WHITE,'mm')
# right column: big number + sentence
text(im,(W-M,214),'המשכן עמד בשילה',84,WHITE)
text(im,(W-M,322),'כמעט ארבע מאות שנה',60,LB)
num=Image.new('L',(W,H),0); ImageDraw.Draw(num).text((W-M,470),'369',font=font(300),fill=255,anchor='ra')
put(im,ImageChops.offset(num,10,14).filter(ImageFilter.GaussianBlur(14)),(0,0,0),0.5)
put(im,num,WHITE,1)
text(im,(W-M,800),'שנים',56,LB)
text(im,(W-M,880),'מימי יהושע ועד ימי עלי הכהן',34,ICE,alpha=0.9)
text(im,(W-M,930),'שילה הייתה המרכז הרוחני הראשון',34,ICE,alpha=0.9)
text(im,(W-M,976),'של עם ישראל בארצו',34,ICE,alpha=0.9)
# bottom band
shard(im,[(0,1176),(W,1150),(W,H),(0,H)],BLUE,1)
text(im,(W-M,1222),'"ימי אהל מועד שבשילה שלש מאות ושישים ותשע שנה"',32,WHITE)
text(im,(W-M,1272),'תלמוד בבלי, זבחים קיח, ב',24,ICE,alpha=0.8)
text(im,(M,1272),'היום: היישוב שילה, בנימין',24,ICE,'la',alpha=0.8)
finish(im,HERE+'/post.jpg',g=4)
print('ok')
