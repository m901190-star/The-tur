import math, os, urllib.request, numpy as np
from PIL import Image
Z = 12
LAT0, LAT1 = 45.22, 45.46          # Brides-les-Bains .. Val Thorens / Courchevel
LON0, LON1 = 6.42, 6.78
def xy(lat, lon, z):
    n = 2 ** z
    x = (lon + 180.0) / 360.0 * n
    r = math.radians(lat)
    y = (1.0 - math.log(math.tan(r) + 1/math.cos(r)) / math.pi) / 2.0 * n
    return x, y
x0, y1 = xy(LAT0, LON0, Z)
x1, y0 = xy(LAT1, LON1, Z)
tx0, tx1 = int(math.floor(x0)), int(math.floor(x1))
ty0, ty1 = int(math.floor(y0)), int(math.floor(y1))
print("tiles x %d..%d  y %d..%d" % (tx0, tx1, ty0, ty1))
os.makedirs("dem", exist_ok=True)
cols = []
for ty in range(ty0, ty1 + 1):
    row = []
    for tx in range(tx0, tx1 + 1):
        f = "dem/%d_%d_%d.png" % (Z, tx, ty)
        if not os.path.exists(f):
            u = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png" % (Z, tx, ty)
            urllib.request.urlretrieve(u, f)
        a = np.array(Image.open(f).convert("RGB")).astype(np.float64)
        row.append(a[:, :, 0] * 256 + a[:, :, 1] + a[:, :, 2] / 256.0 - 32768.0)
    cols.append(np.hstack(row))
dem = np.vstack(cols)
np.save("dem/dem.npy", dem)
print("dem", dem.shape, "min %.0f max %.0f" % (dem.min(), dem.max()))
