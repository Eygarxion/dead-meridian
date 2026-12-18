import os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import quarantinedecor as F
from core import build_faces, paint_faces, texel_quads, rasterize, rx, ry

def tile(boxes, size=260):
    for b in boxes:
        b.faces = []
        build_faces(b, getattr(b, 'density', None) or 2)
    faces = [f for b in boxes for f in b.faces]
    paint_faces(faces)
    lo = np.min([b.lo for b in boxes], axis=0); hi = np.max([b.hi for b in boxes], axis=0)
    c = (lo + hi) / 2; ext = max(hi - lo)
    out = []
    for yaw, pitch in ((-35, 22), (145, 18)):
        def tf(p, yaw=yaw, pitch=pitch):
            return (rx(pitch) @ ry(yaw) @ (p - c).T).T
        out.append(rasterize(texel_quads(faces), tf, (size, size), size * 0.62 / ext, center=np.array([0.0, 0.0])))
    return out

names = sys.argv[2:] or (list(F.SINGLE) + list(F.MULTI))
tiles = []
for n in names:
    fn = F.SINGLE[n][0] if n in F.SINGLE else F.MULTI[n][0]
    tiles.append((n, tile(fn())))
cols = 4
rows = (len(tiles) + cols - 1) // cols
sheet = Image.new('RGB', (cols * 530, rows * 265), (30, 32, 36))
for k, (n, ts) in enumerate(tiles):
    x, y = (k % cols) * 530, (k // cols) * 265
    sheet.paste(ts[0], (x, y)); sheet.paste(ts[1], (x + 262, y))
sheet.save(sys.argv[1])
