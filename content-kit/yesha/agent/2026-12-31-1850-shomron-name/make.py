# Yesha | feed 4:5 | diagonal split poster: where the name "Shomron" comes from (1 Kings 16:24). Pure graphic, no photo.
import os, sys, math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1350
im=Image.new('RGB',(W,H),WHITE)
# blue lower part with slanted cut
S=2; m=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(m)
d.polygon([(0,760*S),(W*S,600*S),(W*S,H*S),(0,H*S)],fill=255); m=m.resize((W,H),Image.LANCZOS)
im.paste(Image.new('RGB',(W,H),NAVY),(0,0),m)
# hill silhouette (layered), sitting on the cut
def hill(y0,amp,col,alpha,ph):
    hm=Image.new('L',(W*S,H*S),0); pts=[(0,H*S)]
    for x in range(0,W+1,6):
        t=x/W; y=y0-(760-160*t) + 0  # follow cut
        y=760-160*t - amp*math.exp(-((t-0.55)/0.22)**2) - 18*math.sin(t*9+ph)
        pts.append((x*S,y*S))
    pts.append((W*S,H*S)); ImageDraw.Draw(hm).polygon(pts,fill=255)
    put(im,hm.resize((W,H),Image.LANCZOS),col,alpha)
hill(0,230,MID,0.35,1.0); hill(0,150,BLUE,0.85,2.2); hill(0,60,NAVY,1,0.4)
logo_b=Image.open(ROOT+'/clients/yesha/logo.png').convert('RGBA'); lw=150; logo_b=logo_b.resize((lw,int(logo_b.height*lw/logo_b.width)),Image.LANCZOS)
im.paste(logo_b,(W-M-lw+10,50),logo_b)
text(im,(W-M,170),'מאיפה בא השם',58,MID)
text(im,(W-M,250),'שומרון',190,NAVY)
# lower text on navy
text(im,(W-M,880),'עמרי מלך ישראל קנה הר',44,WHITE)
text(im,(W-M,936),'מאדם בשם שמר, ובנה עליו עיר.',44,WHITE)
text(im,(W-M,992),'את העיר קרא על שם בעל ההר.',44,LB)
# verse box
q='״ויקרא את שם העיר אשר בנה על שם שמר אדני ההר שמרון״'
text(im,(W-M,1110),q,30,ICE)
text(im,(W-M,1156),'מלכים א טז, כד',26,LB)
im.save(HERE+'/post.jpg',quality=93); print('ok')
