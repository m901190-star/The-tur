# Yesha | feed 4:5 | evergreen list: communities in J&S whose names come from the Tanakh. White bg, 2x3 tile grid.
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image, ImageDraw, ImageFilter
W,H=1080,1350
im=Image.new('RGB',(W,H),WHITE)
text(im,(W-M,90),'השם הזה',40,MID)
text(im,(W-M,140),'מופיע בתנ״ך',96,NAVY)
text(im,(W-M,262),'שישה יישובים ביהודה ושומרון ששמם לקוח מהפסוקים',32,DEEP,alpha=0.75)
T=[('אלון מורה','"עד מקום שכם עד אלון מורה"','בראשית יב, ו'),
   ('קריית ארבע','"בקרית ארבע היא חברון"','בראשית כג, ב'),
   ('בית אל','"ויקרא את שם המקום ההוא בית אל"','בראשית כח, יט'),
   ('שילה','"ויקהלו כל עדת בני ישראל שלה"','יהושע יח, א'),
   ('עפרה','"והעוים והפרה ועפרה"','יהושע יח, כג'),
   ('תקוע','"אשר היה בנקדים מתקוע"','עמוס א, א')]
cols=[NAVY,BLUE,MID,BLUE,NAVY,MID]
gx,gy=M,340; gap=18; tw_=(W-2*M-gap)//2; th=(1190-gy-2*gap)//3
d=ImageDraw.Draw(im)
for i,(n,v,r) in enumerate(T):
    c=i%2; row=i//2
    x1=W-M-c*(tw_+gap); x0=x1-tw_; y0=gy+row*(th+gap); y1=y0+th
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rounded_rectangle([x0,y0+10,x1,y1+10],18,fill=255)
    put(im,sh.filter(ImageFilter.GaussianBlur(12)),DEEP,0.25)
    d.rounded_rectangle([x0,y0,x1,y1],18,fill=cols[i])
    d.rectangle([x1-10,y0+30,x1,y0+86],fill=LB if cols[i]!=MID else WHITE)
    text(im,(x1-36,y0+28),n,62,WHITE)
    text(im,(x1-36,y0+128),v,25,ICE,alpha=0.95)
    text(im,(x1-36,y0+172),r,22,LB if cols[i]!=MID else ICE,alpha=0.9)
d.line([(M,1222),(W-M,1222)],fill=ICE,width=3)
lg=Image.open(ROOT+'/clients/yesha/logo.png').convert('RGBA'); lw=100
lg=lg.resize((lw,int(lg.height*lw/lg.width)),Image.LANCZOS); im.paste(lg,(M,1238),lg)
text(im,(W-M,1290),'ההתיישבות חוזרת למקומות של התנ״ך',34,NAVY,'rm')
finish(im,HERE+'/post.jpg',g=2)
print('ok', th)
