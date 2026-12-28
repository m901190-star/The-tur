# Map helpers for Yesha posts. Data: Natural Earth 1:50m admin-0 (public domain), Atlantic subset.
import json, math, os
from PIL import Image, ImageDraw, ImageFilter, ImageChops
HERE=os.path.dirname(os.path.abspath(__file__))
_D=json.load(open(HERE+'/geo/ne50_atlantic.geojson'))
FEATS={f['properties']['name']:f['geometry'] for f in _D['features']}

def merc(lat): return math.log(math.tan(math.pi/4+math.radians(max(-85,min(85,lat)))/2))

def view(lon0,lon1,lat_c,cx,cy,width):
    """Mercator projection mapping lon0..lon1 onto `width` px, centred on (cx,cy) at lat_c."""
    k=width/math.radians(lon1-lon0); lonc=(lon0+lon1)/2; mc=merc(lat_c)
    return lambda lo,la:(cx+math.radians(lo-lonc)*k, cy-(merc(la)-mc)*k)

def rings(geom):
    if geom['type']=='Polygon': return geom['coordinates']
    return [r for poly in geom['coordinates'] for r in poly]

def mask(names,P,size,ss=3,exclude=()):
    m=Image.new('L',(size[0]*ss,size[1]*ss),0); d=ImageDraw.Draw(m)
    names=FEATS.keys() if names is None else names
    for n in names:
        if n in exclude or n not in FEATS: continue
        for ring in rings(FEATS[n]):
            pts=[P(lo,la) for lo,la in ring]
            if max(x for x,y in pts)<-200 or min(x for x,y in pts)>size[0]+200: continue
            if max(y for x,y in pts)<-200 or min(y for x,y in pts)>size[1]+200: continue
            if len(pts)>2: d.polygon([(x*ss,y*ss) for x,y in pts],fill=255)
    return m.resize(size,Image.LANCZOS)

def outline(m,w=3): return ImageChops.subtract(m.filter(ImageFilter.MaxFilter(w)),m)
