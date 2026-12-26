import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw

from core import Box, build_faces, pack, paint_faces, blit, texel_quads, rasterize, rot_xyz, rot_zyx, rx, ry, rz, euler_xyz
import mats as M

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
MODEL_DIR = os.path.join(ROOT, 'res/assets/deadmeridian/models/item')
TEX_DIR = os.path.join(ROOT, 'res/assets/deadmeridian/textures/item/weapon')
PREV_DIR = os.path.join(ROOT, 'build/preview')

DENSITY = 2
TP_SCALE = 0.52
FP_SCALE = 0.42
SPRITE_GRIP = np.array([3.0, 3.0, 8.0])


def vanilla_q(t, rot, s, p):
    return np.array(t) / 16 + rot_xyz(rot) @ (s * (p / 16 - 0.5))


Q_TP = vanilla_q((0, 4, 0.5), (0, -90, 55), 0.85, SPRITE_GRIP)
Q_FP = vanilla_q((1.13, 3.2, 1.13), (0, -90, 25), 0.68, SPRITE_GRIP)


def solve_translation(q, rot, s, grip):
    t = q - rot_xyz(rot) @ (s * (np.array(grip) / 16 - 0.5))
    return [round(float(v) * 16, 3) for v in t]


def all_vertices(boxes):
    pts = []
    for b in boxes:
        lo, hi = b.lo, b.hi
        corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
        pts.append(b.transform(corners))
    return np.concatenate(pts)


def fit(boxes, rot, extent, axes=(0, 1)):
    v = all_vertices(boxes) / 16 - 0.5
    r = (rot_xyz(rot) @ v.T).T
    lo, hi = r.min(0), r.max(0)
    span = max(hi[a] - lo[a] for a in axes)
    s = extent / span
    c = (lo + hi) / 2
    t = [-s * c[0], -s * c[1], -s * c[2]]
    return [round(float(x) * 16, 3) for x in t], round(float(s), 4)


def displays(boxes, grip, gui_tilt=(0, 28, 0), tp_rot=(0, -90, 10), fp_rot=(0, -90, -20), one_handed=False):
    v = all_vertices(boxes)
    length = v[:, 1].max() - v[:, 1].min()
    boost = 1.2 * max(1.0, 28.0 / length) ** 0.6 if one_handed else max(1.0, 24.0 / length) ** 0.6
    tps = round(TP_SCALE * boost, 3)
    fps = round(FP_SCALE * boost, 3)
    gui_rot = euler_xyz(rz(-45) @ rot_xyz(gui_tilt))
    gt, gs = fit(boxes, gui_rot, 15.5 / 16)
    grt, grs = fit(boxes, (0, 0, -45), 0.55)
    fxt, fxs = fit(boxes, (0, 180, -45), 0.9)
    return {
        'thirdperson_righthand': {'rotation': list(tp_rot), 'translation': solve_translation(Q_TP, tp_rot, tps, grip), 'scale': [tps] * 3},
        'firstperson_righthand': {'rotation': list(fp_rot), 'translation': solve_translation(Q_FP, fp_rot, fps, grip), 'scale': [fps] * 3},
        'gui': {'rotation': gui_rot, 'translation': gt, 'scale': [gs] * 3},
        'ground': {'rotation': [0, 0, -45], 'translation': grt, 'scale': [grs] * 3},
        'fixed': {'rotation': [0, 180, -45], 'translation': fxt, 'scale': [fxs] * 3},
        'head': {'rotation': [0, 180, 0], 'translation': [0, 13, 7], 'scale': [0.6] * 3},
    }


def check_range(name, boxes):
    v = all_vertices(boxes)
    if v.min() < -16 or v.max() > 32:
        raise SystemExit('%s out of range %.2f %.2f' % (name, v.min(), v.max()))
    for b in boxes:
        if b.rot and b.rot[1] not in (-45, -22.5, 0, 22.5, 45):
            raise SystemExit('%s bad angle %s' % (name, b.rot))


def build(name, boxes, grip, model_dir=None, tex_dir=None, tex_ref=None, display=None, extra=None, density=None, **kw):
    model_dir = model_dir or MODEL_DIR
    tex_dir = tex_dir or TEX_DIR
    tex_ref = tex_ref or 'deadmeridian:item/weapon/' + name
    check_range(name, boxes)
    for b in boxes:
        b.faces = []
        build_faces(b, getattr(b, 'density', None) or density or DENSITY)
    faces = [f for b in boxes for f in b.faces]
    paint_faces(faces)
    rects = [(f.rgba.shape[1], f.rgba.shape[0]) for f in faces]
    size, placed = pack(rects)
    tex = np.zeros((size, size, 4))
    elements = []
    extra_tex = {}
    for b in boxes:
        el = {'from': [round(v, 4) for v in b.lo], 'to': [round(v, 4) for v in b.hi], 'faces': {}}
        if b.rot:
            axis, angle, origin = b.rot
            el['rotation'] = {'angle': angle, 'axis': axis, 'origin': [round(v, 4) for v in origin]}
        if getattr(b, 'glow', False):
            el['shade'] = False
            el['neoforge_data'] = {'block_light': 15, 'sky_light': 15}
        overlay = getattr(b, 'overlay', {})
        for f in b.faces:
            if f.name in overlay:
                key, ref = overlay[f.name]
                el['faces'][f.name] = {'uv': [0, 0, 16, 16], 'texture': '#' + key}
                extra_tex[key] = ref
                continue
            k = faces.index(f)
            x, y = placed[k]
            blit(tex, f, x, y)
            H, W = f.rgba.shape[:2]
            uv = [x * 16 / size, y * 16 / size, (x + W) * 16 / size, (y + H) * 16 / size]
            el['faces'][f.name] = {'uv': [round(v, 4) for v in uv], 'texture': '#0'}
        elements.append(el)
    os.makedirs(model_dir, exist_ok=True)
    os.makedirs(tex_dir, exist_ok=True)
    Image.fromarray(tex.astype(np.uint8), 'RGBA').save(os.path.join(tex_dir, name + '.png'))
    model = dict(extra or {})
    model['textures'] = dict({'0': tex_ref, 'particle': tex_ref}, **extra_tex)
    model['elements'] = elements
    if display is not False:
        model['display'] = display if display is not None else displays(boxes, grip, **kw)
    json.dump(model, open(os.path.join(model_dir, name + '.json'), 'w'), indent=1)
    return model, faces, size


def humanoid():
    skin = M.solid((196, 150, 120), 0.04)
    shirt = M.solid((70, 92, 120), 0.05)
    pants = M.solid((52, 56, 70), 0.05)
    parts = {
        'head': ((0, 0, 0), [Box((-4, -8, -4), (4, 0, 4), skin)]),
        'body': ((0, 0, 0), [Box((-4, 0, -2), (4, 12, 2), shirt)]),
        'right_arm': ((-5, 2, 0), [Box((-3, -2, -2), (1, 10, 2), skin)]),
        'left_arm': ((5, 2, 0), [Box((-1, -2, -2), (3, 10, 2), skin)]),
        'right_leg': ((-1.9, 12, 0), [Box((-2, 0, -2), (2, 12, 2), pants)]),
        'left_leg': ((1.9, 12, 0), [Box((-2, 0, -2), (2, 12, 2), pants)]),
    }
    for _, (_, bs) in parts.items():
        for b in bs:
            build_faces(b, 1)
            paint_faces(b.faces)
    return parts


SWORD_REF = None


def sprite_sword():
    global SWORD_REF
    if SWORD_REF is None:
        red = M.solid((230, 40, 40), 0.0)
        bs = [Box((i, i, 7.5), (i + 1, i + 1, 8.5), red) for i in range(2, 15)]
        for b in bs:
            build_faces(b, 1)
            paint_faces(b.faces)
        SWORD_REF = [f for b in bs for f in b.faces]
    return SWORD_REF


def item_space(disp, pts):
    t = np.array(disp['translation']) / 16
    R = rot_xyz(disp['rotation'])
    s = disp['scale'][0]
    return t + (R @ (s * (pts / 16 - 0.5)).T).T


ARM_ROT = (-18, 0, 0)


def tp_model_space(disp, pts):
    b = item_space(disp, pts) + np.array([1 / 16, 0.125, -0.625])
    b = (rx(-90) @ ry(180) @ b.T).T * 16
    return np.array([-5, 2, 0]) + (rot_zyx(ARM_ROT) @ b.T).T


def humanoid_quads(parts):
    quads = []
    for name, (pivot, bs) in parts.items():
        rot = ARM_ROT if name == 'right_arm' else (0, 0, 0)
        m = rot_zyx(rot)
        for corners, col, box, n in texel_quads([f for b in bs for f in b.faces]):
            quads.append((np.array(pivot) + (m @ corners.T).T, col, _Ident(), m @ n))
    return quads


def _wrap(quads):
    out = []
    for corners, col, box, n in quads:
        out.append((corners, col, _Ident(), n))
    return out


class _Ident:
    def rotation_matrix(self):
        return None


def world_view(yaw, pitch):
    V = rx(pitch) @ ry(yaw)

    def f(p):
        q = p * np.array([-1, -1, 1])
        return (V @ q.T).T
    return f


def tp_quads(model_faces, disp, ref=False):
    quads = []
    for corners, col, box, n in texel_quads(model_faces):
        c = tp_model_space(disp, corners)
        nn = tp_model_space(disp, corners[:1] + box_n(box, n)) - tp_model_space(disp, corners[:1])
        quads.append((c, col, _Ident(), nn[0] / np.linalg.norm(nn[0])))
    return quads


def box_n(box, n):
    r = box.rotation_matrix()
    return (n if r is None else r[0] @ n)[None, :] * 0.01


def preview(name, model, faces, size):
    disp = model['display']
    tiles = []
    for yaw, pitch in ((0, 0), (90, 0), (-35, 20)):
        def tf(p, yaw=yaw, pitch=pitch):
            return (rx(pitch) @ ry(yaw) @ (p - 8).T).T
        tiles.append(rasterize(texel_quads(faces), tf, (300, 300), 6.5))
    g = disp['gui']

    def gui_space(p):
        return item_space(g, p)
    gui = rasterize(texel_quads(faces), gui_space, (160, 160), 160, center=np.array([0.0, 0.0]), bg=(139, 139, 139), light=(-0.3, 0.6, 1.0), ambient=0.6)
    d = ImageDraw.Draw(gui)
    d.rectangle([0, 0, 159, 159], outline=(60, 60, 60))
    small = gui.resize((48, 48), Image.BILINEAR).resize((96, 96), Image.NEAREST)
    parts = humanoid()
    hq = humanoid_quads(parts)
    tp_imgs = []
    tq = tp_quads(faces, disp['thirdperson_righthand'])
    ref = [(c, np.array([230.0, 40, 40]), _Ident(), n) for c, _, _, n in tp_quads(sprite_sword(), {'translation': [0, 4, 0.5], 'rotation': [0, -90, 55], 'scale': [0.85] * 3})]
    for yaw, pitch, with_ref in ((150, 10, False), (90, 0, True), (200, 15, False)):
        qs = hq + tq + (ref if with_ref else [])
        tp_imgs.append(rasterize(qs, world_view(yaw, pitch), (300, 300), 5.5, center=np.array([-2.0, -4.0])))
    fp = fp_image(faces, disp['firstperson_righthand'])
    W = 300 * 3 + 20
    sheet = Image.new('RGB', (W, 300 * 2 + 210), (30, 32, 36))
    for k, t in enumerate(tiles):
        sheet.paste(t, (k * 310, 0))
    for k, t in enumerate(tp_imgs):
        sheet.paste(t, (k * 310, 310))
    sheet.paste(gui, (0, 620))
    sheet.paste(small, (170, 620))
    sheet.paste(fp, (280, 620))
    os.makedirs(PREV_DIR, exist_ok=True)
    sheet.save(os.path.join(PREV_DIR, name + '.png'))


def fp_image(faces, disp):
    f = 1 / math.tan(math.radians(35))
    H = 200
    Wd = int(H * 16 / 9)

    def space(p):
        return item_space(disp, p) + np.array([0.56, -0.52, -0.72])

    def proj(v):
        return np.stack([f * v[:, 0] / -v[:, 2], f * v[:, 1] / -v[:, 2]], axis=1)
    def rspace(p):
        return item_space({'translation': [1.13, 3.2, 1.13], 'rotation': [0, -90, 25], 'scale': [0.68] * 3}, p) + np.array([0.56, -0.52, -0.72])
    mine = [(space(c), col, _Ident(), n) for c, col, box, n in texel_quads(faces)]
    refq = [(rspace(c), np.array([235.0, 60, 60]), _Ident(), n) for c, col, box, n in texel_quads(sprite_sword())]
    return rasterize(refq + mine, lambda p: p, (Wd, H), H / 2, center=np.array([0.0, 0.0]), project=proj, bg=(70, 110, 150), cull=False)
