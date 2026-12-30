# Yesha | feed 4:5 | evergreen: Abraham buys the Cave of Machpelah, 400 shekels (Gen 23:16). Night photo, vertical blue rail.
# Photo: machpela-night.jpg from the council's archive (used in 2026-11-hebron-chat-carousel).
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1350
im=grade_photo(Image.open(HERE+'/photo.jpg'),W,H,0.45)
put(im,vgrad(W,H,[(0,0.55),(0.3,0.15),(0.55,0.1),(0.62,0.55),(0.8,0.85),(1,0.95)]),DEEP)

# vertical blue rail on the right with the verse reference
RX0=W-120
rail=Image.new('L',(W,H),0); ImageDraw.Draw(rail).rectangle([RX0,0,W,H],fill=255)
put(im,rail,BLUE,0.88)
vt=Image.new('RGBA',(700,110),(0,0,0,0)); text(vt,(350,55),'בראשית כג, טז',52,WHITE,'mm')
vt=vt.rotate(90,expand=True); im.paste(vt,(RX0+5,560),vt)
# move logo left of the rail: redraw shade over area handled by logo() at right; rail covers it -> put logo again on rail top
lg=Image.open(ROOT+'/clients/yesha/logo_white.png').convert('RGBA'); lw=96
lg=lg.resize((lw,int(lg.height*lw/lg.width)),Image.LANCZOS); im.paste(lg,(RX0+12,60),lg)
X=RX0-56
text(im,(X,160),'הקנייה הראשונה',88,WHITE)
text(im,(X,265),'בארץ ישראל',88,LB)
text(im,(X,880),'400',200,WHITE)
text(im,(X,1068),'שקל כסף',58,LB)
text(im,(430,960),'אברהם אבינו קנה',36,ICE,alpha=0.9)
text(im,(430,1008),'את מערת המכפלה',36,ICE,alpha=0.9)
text(im,(430,1056),'בחברון, במחיר מלא',36,ICE,alpha=0.9)
d=ImageDraw.Draw(im); d.line([(M,1220),(X,1220)],fill=LB,width=2)
text(im,(X,1262),'"וישקל אברהם לעפרן את הכסף... ארבע מאות שקל כסף עבר לסחר"',27,WHITE,alpha=0.9)
finish(im,HERE+'/post.jpg',g=4)
print('ok')
