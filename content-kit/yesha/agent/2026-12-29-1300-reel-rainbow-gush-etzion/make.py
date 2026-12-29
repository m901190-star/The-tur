# Yesha | reel 9:16 | double rainbow, east Gush Etzion. Moshe's 2 clips (src/, not in git).
# Full-width blue stripe with centred white text slides in; white tag box on top fades in (council reel look). Silent: music added in Instagram.
import os, sys, subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kit')
from yesha_kit import *
from PIL import Image
W,H=1080,1920
BY0,BY1=1300,1500          # stripe band (like the council's "הפגנת חירום" reel)
CLIPS=[('IMG_6184.mov',0,3.6),('IMG_6185.mp4',0,9.7)]
total=sum(c[2] for c in CLIPS)
# stripe: solid blue, slightly see-through, full width, two centred white lines
band=Image.new('RGBA',(W,H),(0,0,0,0))
m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rectangle([0,BY0,W,BY1],fill=255)
put(band,m,BLUE,0.86)
text(band,(W/2,BY0+58),'תיעוד מרהיב',66,WHITE,'mm')
text(band,(W/2,BY0+140),'ממזרח גוש עציון',66,WHITE,'mm')
band.save(HERE+'/ov/band.png')
# tag: white box with blue text, sitting on top of the stripe
tt=Image.new('RGBA',(W,H),(0,0,0,0))
lab='חורף בריא'; fs=54; tw_=tw(lab,fs); px,py=44,22
x0,x1=W/2-tw_/2-px,W/2+tw_/2+px; y1=BY0-14; y0=y1-fs-2*py
sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rectangle([x0,y0+8,x1,y1+8],fill=255)
put(tt,sh.filter(ImageFilter.GaussianBlur(10)),(0,0,0),0.35)
ImageDraw.Draw(tt).rectangle([x0,y0,x1,y1],fill=WHITE)
text(tt,(W/2,(y0+y1)/2),lab,fs,BLUE,'mm')
tt.save(HERE+'/ov/title.png')
lg=Image.new('RGBA',(W,H),(0,0,0,0)); put(lg,vgrad(W,H,[(0,0.32),(0.08,0.18),(0.22,0),(1,0)]),DEEP); logo(lg,y=90,w=170); lg.save(HERE+'/ov/logo.png')

vf=(f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=30,setsar=1,"
    "eq=contrast=1.05:saturation=1.15,format=yuv420p")
parts=[]
for i,(f,ss,d) in enumerate(CLIPS):
    o=f'{HERE}/ov/c{i}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(ss),'-t',str(d),'-i',f'{HERE}/src/{f}','-vf',vf,'-an',
                    '-c:v','libx264','-crf','16','-preset','medium',o],check=True); parts.append(o)
open(HERE+'/ov/list.txt','w').write(''.join(f"file '{p}'\n" for p in parts))
slide="if(lt(t\\,0.55)\\,W*pow(1-t/0.55\\,3)\\,0)"
fc=(f"[0:v]null[v1];"
    f"[1:v]format=rgba[band];[v1][band]overlay=x='{slide}':y=0[v2];"
    f"[2:v]format=rgba,fade=in:st=0.6:d=0.3:alpha=1[ti];[v2][ti]overlay=0:0[v3];"
    f"[v3][3:v]overlay=0:0,fade=in:st=0:d=0.3,fade=out:st={total-0.5}:d=0.5,format=yuv420p[v]")
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',HERE+'/ov/list.txt',
                '-loop','1','-i',HERE+'/ov/band.png','-loop','1','-i',HERE+'/ov/title.png','-loop','1','-i',HERE+'/ov/logo.png',
                '-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-filter_complex',fc,'-map','[v]','-map','4:a','-t',str(total),
                '-c:v','libx264','-crf','18','-preset','medium','-c:a','aac','-b:a','128k','-movflags','+faststart',
                HERE+'/yesha-reel-rainbow-gush-etzion.mp4'],check=True)
# cover
subprocess.run(['ffmpeg','-v','error','-y','-ss','1.8','-i',HERE+'/src/IMG_6184.mov','-frames:v','1','-vf',
                f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}',HERE+'/ov/cover_src.png'],check=True)
cv=grade_photo(Image.open(HERE+'/ov/cover_src.png'),W,H,0.5).convert('RGBA')
cv.alpha_composite(Image.open(HERE+'/ov/band.png')); cv.alpha_composite(Image.open(HERE+'/ov/title.png')); cv.alpha_composite(Image.open(HERE+'/ov/logo.png'))
finish(cv.convert('RGB'),HERE+'/cover.jpg',g=4)
print('ok',total)
