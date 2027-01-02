# Yesha | STORY 9:16 | "Mi Sheberach" for IDF soldiers, over AI illustration of jets over J&S hills (Higgsfield, marked illustration).
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1920
im=Image.open(HERE+'/jets_ai.png').convert('RGB').resize((W,int(2048*W/1152)),Image.LANCZOS).crop((0,0,W,H))
put(im,vgrad(W,H,[(0,0.55),(0.5,0.25),(0.6,0),(0.82,0),(1,0.7)]),DEEP)
logo(im,y=70,w=170)
text(im,(W/2,330),'מי שברך',150,WHITE,'mm')
text(im,(W/2,445),'לחיילי צה״ל ולכוחות הביטחון',44,LB,'mm')
d=ImageDraw.Draw(im); d.rectangle([W/2-60,505,W/2+60,511],fill=LB)
lines=[('מי שברך אבותינו אברהם יצחק ויעקב',ICE),('הוא יברך את חיילי צבא ההגנה לישראל',WHITE),
 ('ואנשי כוחות הביטחון',WHITE),('העומדים על משמר ארצנו וערי אלהינו',ICE),('',None),
 ('הקדוש ברוך הוא ישמור ויציל את חיילינו',WHITE),('מכל צרה וצוקה ומכל נגע ומחלה',WHITE),
 ('וישלח ברכה והצלחה בכל מעשה ידיהם',ICE),('',None),('ויעטרם בכתר ישועה ובעטרת נצחון',LB)]
y=590
for s,col in lines:
    if not s: y+=28; continue
    text(im,(W/2,y),s,40,col,'mm'); y+=60
text(im,(W/2,1735),'ונאמר אמן',86,WHITE,'mm')
text(im,(M,H-40),'תמונת אילוסטרציה',20,WHITE,'lm',alpha=0.7)
finish(im,HERE+'/story.jpg',g=2); print('ok')
