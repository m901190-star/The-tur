# Yesha | story 9:16 | Shabbat Shalom, parashat Shemot (Shabbat 2.1.2027). Sunset still from Moshe's footage (IMG_4245). For Friday.
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1920
im=Image.open(HERE+'/photo.png').convert('RGB').resize((W,H))
put(im,vgrad(W,H,[(0,0.45),(0.12,0.05),(0.45,0),(0.6,0.35),(0.8,0.85),(1,0.95)]),DEEP)
logo(im,y=110,w=180)
d=ImageDraw.Draw(im)
text(im,(W/2,1360),'שבת שלום',140,WHITE,'mm')
d.line([(W/2-160,1460),(W/2+160,1460)],fill=LB,width=3)
text(im,(W/2,1530),'פרשת שמות',62,LB,'mm')
text(im,(W/2,1610),'מיהודה ושומרון',44,ICE,'mm',alpha=0.9)
finish(im,HERE+'/story.jpg',g=3)
print('ok')
