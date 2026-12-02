import math, numpy as np
Z, TX0, TY0 = 12, 2121, 1466
def ll2px(lat, lon):
    n = 2 ** Z * 256
    x = (lon + 180.0) / 360.0 * n
    r = math.radians(lat)
    y = (1.0 - math.log(math.tan(r) + 1/math.cos(r)) / math.pi) / 2.0 * n
    return x - TX0 * 256, y - TY0 * 256
PLACES = {
 "Val Thorens":      (45.2978, 6.5800, 2300),
 "Les Menuires":     (45.3230, 6.5410, 1850),
 "Méribel":          (45.3980, 6.5660, 1450),
 "Mottaret":         (45.3740, 6.5720, 1750),
 "Courchevel 1850":  (45.4150, 6.6340, 1850),
 "La Tania":         (45.4280, 6.5980, 1400),
 "Col de la Loze":   (45.4100, 6.6050, 2304),
 "Col de la Chambre":(45.3350, 6.5850, 2850),
 "Saulire":          (45.3960, 6.6090, 2740),
 "Tougnète":         (45.3600, 6.5460, 2437),
}
if __name__ == "__main__":
    dem = np.load("dem/dem.npy")
    print("dem", dem.shape)
    for k,(la,lo,alt) in PLACES.items():
        x,y = ll2px(la,lo)
        if 0<=int(y)<dem.shape[0] and 0<=int(x)<dem.shape[1]:
            h = dem[int(y), int(x)]
            print("%-19s map %5d m   dem %5.0f m   diff %+5.0f" % (k, alt, h, h-alt))
        else:
            print("%-19s OUT OF TILE (%.0f,%.0f)" % (k, x, y))
