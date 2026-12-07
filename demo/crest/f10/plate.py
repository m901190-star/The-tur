import sys, numpy as np
from PIL import Image
src = Image.open("burn-flake.png")
W,H = src.size
SZ = 1016
def plate(ink, ground, name):
    scale = (SZ*0.955)/max(W,H)
    nw,nh = int(W*scale), int(H*scale)
    a = np.asarray(src.resize((nw,nh), Image.LANCZOS))[:,:,3].astype(np.float32)/255
    bg = np.zeros((SZ,SZ,3), np.float32); bg[:,:] = ground
    x0,y0 = (SZ-nw)//2, (SZ-nh)//2
    reg = bg[y0:y0+nh, x0:x0+nw]
    bg[y0:y0+nh, x0:x0+nw] = reg*(1-a[...,None]) + np.array(ink,np.float32)*a[...,None]
    Image.fromarray(bg.astype(np.uint8)).save(name)
plate((74,41,20),(239,231,216),"fl-cream.png")
plate((201,169,97),(14,26,40),"fl-navy.png")
plate((38,24,14),(255,255,255),"fl-white.png")
print("done")
