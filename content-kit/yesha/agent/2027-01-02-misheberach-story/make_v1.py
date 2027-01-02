# Yesha | STORY 9:16 | "Mi Sheberach" prayer for IDF soldiers (excerpt, no niqqud). Dignified, pure graphic.
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1920
im=Image.new('RGB',(W,H),DEEP)
c,m=glow(W,H,540,760,760,BLUE,0.6); im.paste(c,(0,0),m)
im=grain(im,3) if 'grain' in globals() and False else im
# flag-like thin stripes top and bottom
d=ImageDraw.Draw(im)
for y in (250,286): d.rectangle([M,y,W-M,y+10],fill=LB)
for y in (1668,1704): d.rectangle([M,y,W-M,y+10],fill=LB)
logo(im,y=70,w=170) if True else None
text(im,(W/2,420),'מי שברך',150,WHITE,'mm')
text(im,(W/2,540),'לחיילי צה״ל ולכוחות הביטחון',46,LB,'mm')
lines=[('מי שברך אבותינו',ICE),('אברהם יצחק ויעקב',ICE),('הוא יברך את חיילי צבא ההגנה לישראל',WHITE),
 ('ואנשי כוחות הביטחון',WHITE),('העומדים על משמר ארצנו וערי אלהינו',ICE),
 ('',None),('הקדוש ברוך הוא ישמור ויציל את חיילינו',WHITE),('מכל צרה וצוקה ומכל נגע ומחלה',WHITE),
 ('וישלח ברכה והצלחה בכל מעשה ידיהם',ICE),('',None),('ויעטרם בכתר ישועה ובעטרת נצחון',LB)]
y=700
for s,col in lines:
    if not s: y+=40; continue
    text(im,(W/2,y),s,46,col,'mm'); y+=72
text(im,(W/2,1560),'ונאמר אמן',78,WHITE,'mm')
im.save(HERE+'/story.jpg',quality=93); print('ok')
