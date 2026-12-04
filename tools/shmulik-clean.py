import numpy as np
from PIL import Image
from rembg import remove, new_session
from scipy import ndimage

D='/tmp/claude-0/-home-user-The-tur/59221518-5b65-5048-877a-713c1f646d3d/scratchpad'
src = Image.open('/home/user/The-tur/photos/shmulik.jpg').convert('RGBA')
cut = remove(src, session=new_session('u2net_human_seg'), alpha_matting=True,
             alpha_matting_foreground_threshold=250,
             alpha_matting_background_threshold=15, alpha_matting_erode_size=8)
a = np.array(cut); H,W = a.shape[:2]
lum = a[:,:,:3].astype(np.int16).mean(axis=2)
ys, xs = np.mgrid[0:H,0:W]

# the shop's white jacket -- the only near-white thing left of him
k = (xs < 420) & (ys < 1560) & (lum > 150); a[k] = 0
print('rack   %7d px' % k.sum())
# the helmet shelf above his head
k = (ys < 620) & (lum > 120); a[k] = 0
print('shelf  %7d px' % k.sum())
# every soft halo and the translucent smear beside the goggles
al = a[:,:,3].astype(np.int16)
k = (al > 0) & (al < 150); a[k] = 0
print('halo   %7d px' % k.sum())

m = a[:,:,3] > 24
lab,n = ndimage.label(m)
if n > 1:
    s = ndimage.sum(m, lab, range(1,n+1))
    a[lab != int(np.argmax(s))+1] = 0
    print('blobs  dropped %d, kept %d px' % (n-1, s.max()))
out = Image.fromarray(a); out = out.crop(out.getbbox())
out.save(D+'/shmulik-cut.png'); print('figure', out.size)
