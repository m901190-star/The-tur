# Yesha | evergreen post | winter pasture — Signature system (PHOTO variant)
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image
W,H=1080,1350
im=grade_photo(Image.open(HERE+'/photo.jpg'),W,H,focus_y=0.42)
# top + bottom navy gradients for type
put(im,vgrad(W,H,[(0,0.55),(0.16,0),(0.48,0),(0.72,0.88),(1,0.97)]),DEEP)
c,m=glow(W,H,W*0.9,H*0.62,W*0.7,BLUE,0.45); im.paste(c,(0,0),m)
put(im,contours(W,H,seed=4),LB,0.10)
frame_marks(im)
logo(im)
chip(im,M,M,'עונות ביהודה ושומרון')
headline3d(im,(W-M,800),'החורף הירוק',150,depth=14)
shard(im,[(W-M-8,1000),(W-M,1000),(W-M,1120),(W-M-8,1120)],LB,1,shadow=False)
text(im,(W-M-34,998),'אחרי הגשמים הגבעות מוריקות,',46,WHITE)
text(im,(W-M-34,1058),'והעדרים יוצאים שוב למרעה.',46,LB)
footer(im,'צילום: ארכיון')
finish(im,HERE+'/post.jpg')
print('ok')
