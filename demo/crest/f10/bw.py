import numpy as np
from PIL import Image
src = Image.open("burn-flake.png"); W,H = src.size
SZ = 1016
def plate(ink, ground, name, boost=1.0):
    sc = (SZ*0.955)/max(W,H); nw,nh = int(W*sc), int(H*sc)
    a = np.asarray(src.resize((nw,nh), Image.LANCZOS))[:,:,3].astype(np.float32)/255
    a = np.clip(a*boost, 0, 1)
    bg = np.zeros((SZ,SZ,3), np.float32); bg[:,:] = ground
    x0,y0 = (SZ-nw)//2, (SZ-nh)//2
    r = bg[y0:y0+nh, x0:x0+nw]
    bg[y0:y0+nh, x0:x0+nw] = r*(1-a[...,None]) + np.array(ink,np.float32)*a[...,None]
    Image.fromarray(bg.astype(np.uint8)).save(name)
def trans(ink, name, boost=1.0):
    a = np.asarray(src)[:,:,3].astype(np.float32)/255
    a = np.clip(a*boost,0,1)
    o = np.zeros((H,W,4), np.uint8); o[:,:,:3] = ink; o[:,:,3] = (a*255).astype(np.uint8)
    Image.fromarray(o).save(name)
plate((0,0,0),(255,255,255),"bw-black.png")
plate((255,255,255),(0,0,0),"bw-invert.png", boost=1.12)
trans((0,0,0),"bw-black-t.png")
trans((255,255,255),"bw-white-t.png", boost=1.12)
print("ok")
