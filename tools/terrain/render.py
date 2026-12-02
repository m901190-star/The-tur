"""Three Valleys terrain: real elevation (AWS terrarium z12), snow shading,
sunset sky, ray-marched per screen column with a depth buffer so a route
drawn on the surface is hidden behind nearer ridges."""
import math, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw, ImageFont
from geo import ll2px, PLACES

dem = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dem/dem.npy"))
H, W = dem.shape
MPP = 156543.03392 * math.cos(math.radians(45.35)) / (2 ** 12)   # ~26.9 m per pixel

def sample(xs, ys):
    return dem[np.clip(ys.astype(np.int32), 0, H-1), np.clip(xs.astype(np.int32), 0, W-1)]

def shade(xs, ys):
    xi = np.clip(xs.astype(np.int32), 1, W-2); yi = np.clip(ys.astype(np.int32), 1, H-2)
    dzdx = (dem[yi, xi+1] - dem[yi, xi-1]) / (2*MPP)
    dzdy = (dem[yi+1, xi] - dem[yi-1, xi]) / (2*MPP)
    n = 1.0/np.sqrt(dzdx**2 + dzdy**2 + 1)
    az, al = math.radians(240), math.radians(22)
    lx, ly, lz = math.cos(al)*math.sin(az), -math.cos(al)*math.cos(az), math.sin(al)
    return np.clip((-dzdx*lx - dzdy*ly + lz) * n, 0, 1)

class Cam:
    def __init__(s, pos, look, camh, w, h, fov=66):
        s.cx, s.cy = pos
        s.ang = math.atan2(look[1]-s.cy, look[0]-s.cx)
        s.pz = float(sample(np.array([s.cx]), np.array([s.cy]))[0]) + camh
        s.w, s.h, s.fov = w, h, math.radians(fov)
        s.scale, s.horizon = h*0.80, h*0.42
    def project(s, x, y, z):
        """world (dem px, dem px, metres) -> screen px + distance, or None"""
        dx, dy = x - s.cx, y - s.cy
        d = math.hypot(dx, dy)
        if d < 0.5: return None
        da = math.atan2(dy, dx) - s.ang
        while da > math.pi: da -= 2*math.pi
        while da < -math.pi: da += 2*math.pi
        if abs(da) > s.fov/2 * 1.25: return None
        sx = (da / (s.fov/2) * 0.5 + 0.5) * s.w
        sy = (s.pz - z) / (d * MPP) * s.scale + s.horizon
        return sx, sy, d

def render(cam, zmax=1100):
    w, h = cam.w, cam.h
    img = np.zeros((h, w, 3), np.float32)
    g = np.linspace(0, 1, h)[:, None]
    img[:] = (np.array([.07,.11,.22])*(1-g) + np.array([.99,.74,.48])*g)[:, None, :]
    zbuf = np.full((h, w), 1e9, np.float32)
    ybuf = np.full(w, h, np.int32)
    cols = np.arange(w)
    ca = cam.ang + cam.fov * ((cols + .5)/w - .5)
    dx, dy = np.cos(ca), np.sin(ca)
    z, dz = 1.2, 0.30
    while z < zmax:
        xs, ys = cam.cx + dx*z, cam.cy + dy*z
        hh = sample(xs, ys)
        sy = ((cam.pz - hh) / (z*MPP) * cam.scale + cam.horizon).astype(np.int32)
        sh = shade(xs, ys)
        base = np.stack([.55+.43*sh, .61+.37*sh, .72+.27*sh], 1)
        warm = np.clip((sh-.74)*3.4, 0, 1)[:, None]
        base = base*(1-warm) + np.array([1.0,.87,.70])*warm
        fog = (np.clip(z/zmax, 0, 1)**1.25)
        base = base*(1-fog) + np.array([.84,.79,.80])*fog
        for i in range(w):
            top = max(sy[i], 0)
            if top < ybuf[i]:
                img[top:ybuf[i], i] = base[i]
                zbuf[top:ybuf[i], i] = z
                ybuf[i] = top
        z += dz; dz *= 1.0035
    return img, zbuf
