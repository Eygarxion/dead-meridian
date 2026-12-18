import json
import os
import sys

import numpy as np
from PIL import Image

import mats as M
from core import Box, fbm3, rand2
from blocks import ASSETS, DATA, HORIZONTAL, preview, write
from itembuild import build

SKIN = (176, 168, 150)
BLOOD = (112, 12, 10)


def uv(f):
    H, W = f.pos.shape[:2]
    return (f.i + 0.5) / W, (f.j + 0.5) / H


def dead_skin(seed, tone=SKIN):
    def m(f):
        n = fbm3(f.pos, 1.4, seed)
        g = fbm3(f.pos, 0.6, seed + 3)
        c = M.C(tone) * (0.86 + 0.2 * n)[..., None]
        c = c * np.array([0.97, 1.0, 0.96]) + (g - 0.5)[..., None] * np.array([-8, 6, 4])
        bruise = fbm3(f.pos, 2.2, seed + 9) > 0.7
        c = np.where(bruise[..., None], c * np.array([0.72, 0.72, 0.86]), c)
        return c
    return m


def bloodied(mat, amount, seed):
    def m(f):
        c = np.asarray(mat(f), dtype=float)
        rgb = c[..., :3]
        n = fbm3(f.pos, 1.1, seed)
        k = np.clip((n - (1 - amount)) * 6, 0, 1)
        rgb = rgb * (1 - k[..., None]) + M.C(BLOOD) * (0.8 + 0.3 * fbm3(f.pos, 0.4, seed + 1))[..., None] * k[..., None]
        if c.shape[-1] == 4:
            return np.concatenate([rgb, c[..., 3:]], axis=-1)
        return rgb
    return m


def head(skin, hair, face, seed, style='closed', hair_faces=()):
    base = dead_skin(seed, skin)

    def m(f):
        c = np.asarray(base(f), dtype=float)
        u, v = uv(f)
        if f.name == face:
            if hair is not None:
                c = np.where((v < 0.22)[..., None], M.C(hair) * (0.85 + 0.2 * fbm3(f.pos, 0.5, seed + 4))[..., None], c)
            eye = (v > 0.42) & (v < 0.56) & (((u > 0.2) & (u < 0.4)) | ((u > 0.6) & (u < 0.8)))
            if style == 'closed':
                c = np.where(((v > 0.47) & (v < 0.54) & eye)[..., None], np.array([70, 52, 50.0]), c)
                c = np.where(eye[..., None] & ~((v > 0.47) & (v < 0.54))[..., None], c * 0.8, c)
            elif style == 'open':
                c = np.where(eye[..., None], np.array([196, 196, 180.0]), c)
                pupil = eye & (((u > 0.27) & (u < 0.34)) | ((u > 0.66) & (u < 0.73))) & (v > 0.46)
                c = np.where(pupil[..., None], np.array([40, 34, 30.0]), c)
            elif style == 'skull':
                c = np.where(eye[..., None], np.array([30, 24, 20.0]), c)
                c = np.where(((v > 0.6) & (v < 0.68) & (np.abs(u - 0.5) < 0.06))[..., None], np.array([40, 30, 26.0]), c)
            mouth = (v > 0.72) & (v < 0.8) & (u > 0.33) & (u < 0.67)
            c = np.where(mouth[..., None], np.array([58, 30, 30.0]), c)
            if style != 'skull':
                drip = (u > 0.36) & (u < 0.42) & (v > 0.78)
                c = np.where(drip[..., None], M.C(BLOOD), c)
        elif hair is not None and f.name in hair_faces:
            c = M.C(hair) * (0.82 + 0.22 * fbm3(f.pos, 0.5, seed + 4))[..., None]
        return c
    return m


def cloth(color, seed, blood=0.0):
    mat = M.fabric(color, seed=seed, weave=0.04, wrinkle=0.12)
    return bloodied(mat, blood, seed + 50) if blood else mat


def plane_mat(fn):
    def m(f):
        u, v = uv(f)
        return fn(f, u, v)
    return m


def blood_pool_mat(seed, scale=1.0, cx=0.5, cy=0.5):
    def fn(f, u, v):
        n = fbm3(f.pos * np.array([1, 0, 1]) + seed, 2.0, seed)
        r = np.hypot(u - cx, v - cy) / scale
        a = (r + (n - 0.5) * 0.35) < 0.36
        drops = (rand2(f.i, f.j, seed) > 0.985) & (r < 0.5)
        a = a | drops
        shade = 0.75 + 0.35 * fbm3(f.pos, 0.5, seed + 2)
        rgb = M.C(BLOOD) * shade[..., None] * np.where((r < 0.22)[..., None], 0.75, 1.0)
        return np.concatenate([rgb, np.where(a, 235.0, 0.0)[..., None]], axis=-1)
    return plane_mat(fn)


def flat(lo, hi, mat):
    return Box(lo, hi, mat, skip=('north', 'south', 'east', 'west', 'down'))


from animals import ANIMALS
from corpses import CORPSES, pool_variant, splatter_variant
import structdecor as SD
import citydecor as CD
import milgear as MG


def lamp(lit):
    shell = M.painted((228, 228, 222), chip=0.08, seed=401)
    tube = M.solid((255, 250, 232) if lit else (150, 150, 144), 0.02, seed=402)
    grille = M.steel((190, 192, 196), seed=403)
    b = [Box((1, 14.5, 4), (15, 16, 12), shell)]
    b.append(Box((1.5, 13.5, 4.5), (14.5, 14.5, 11.5), shell))
    t1 = Box((2.5, 12.8, 5.5), (13.5, 13.6, 6.9), tube)
    t2 = Box((2.5, 12.8, 9.1), (13.5, 13.6, 10.5), tube)
    if lit:
        t1.glow = t2.glow = True
    b += [t1, t2]
    for x in (4.5, 8, 11.5):
        b.append(Box((x - 0.3, 12.9, 4.6), (x + 0.3, 13.5, 11.4), grille))
    return b


def stretcher(part):
    frame = M.steel((176, 180, 186), seed=411)
    wheel = M.rubber((34, 34, 36), seed=412)
    sheet = bloodied(M.fabric((214, 222, 226), seed=413, weave=0.05, wrinkle=0.1), 0.18 if part == 'head' else 0.1, 414)
    pad = M.fabric((70, 112, 150), seed=415)
    b = [Box((2, 9.5, 0), (3, 10.5, 16), frame), Box((13, 9.5, 0), (14, 10.5, 16), frame)]
    b.append(Box((2.5, 10.5, 0 if part == 'foot' else 0.5), (13.5, 11.5, 16 if part == 'head' else 15.5), pad))
    b.append(Box((2.6, 11.5, 0 if part == 'foot' else 0.8), (13.4, 12.4, 16 if part == 'head' else 15.2), sheet))
    end = 2.0 if part == 'head' else 13.0
    for x in (2.6, 12.4):
        b.append(Box((x, 1.6, end), (x + 1, 9.5, end + 1), frame))
        b.append(Box((x - 0.3, 0, end - 0.7), (x + 1.3, 1.6, end + 1.7), wheel))
    b.append(Box((3, 4, end + 0.2), (13, 4.8, end + 0.8), frame))
    if part == 'head':
        b.append(Box((3.5, 12.4, 1.2), (12.5, 13.8, 5.2), M.fabric((230, 232, 230), seed=416)))
        b.append(Box((2, 10.5, 0), (14, 14, 0.8), frame))
    else:
        b.append(Box((2, 10.5, 15.2), (14, 12.5, 16), frame))
    return b


def screen_tex(name, frames, w, h):
    os.makedirs(os.path.join(ASSETS, 'textures/block'), exist_ok=True)
    strip = np.concatenate(frames, axis=0).astype(np.uint8)
    Image.fromarray(strip, 'RGBA').save(os.path.join(ASSETS, 'textures/block', name + '.png'))
    if len(frames) > 1:
        json.dump({'animation': {'frametime': 2, 'interpolate': False, 'width': w, 'height': h}},
                  open(os.path.join(ASSETS, 'textures/block', name + '.png.mcmeta'), 'w'), indent=1)


def screen_off(w, h, seed):
    jj, ii = np.mgrid[0:h, 0:w]
    base = 14 + 10 * ((ii / w + (1 - jj / h)) / 2)
    shine = (np.abs((ii - jj * 1.3) - w * 0.25) < 2.5) | (np.abs((ii - jj * 1.3) - w * 0.4) < 1.2)
    c = np.stack([base, base + 2, base + 5], axis=-1)
    c = np.where(shine[..., None], c + 26, c)
    return np.concatenate([c, np.full((h, w, 1), 255.0)], axis=-1)


def color_bars(w, h, t):
    cols = [(192, 192, 192), (192, 192, 0), (0, 192, 192), (0, 192, 0), (192, 0, 192), (192, 0, 0), (0, 0, 192)]
    jj, ii = np.mgrid[0:h, 0:w]
    idx = np.minimum((ii * 7) // w, 6)
    c = np.array(cols, dtype=float)[idx]
    lower = jj > h * 0.72
    c = np.where(lower[..., None], np.where(((ii // 4) % 2 == 0)[..., None], 26.0, 230.0), c)
    box = (np.abs(ii - w / 2) < w * 0.22) & (np.abs(jj - h * 0.4) < h * 0.12)
    c = np.where(box[..., None], 12.0, c)
    txt = box & (np.abs(jj - h * 0.4) < 1.5) & ((ii // 2) % 3 != 0) & (np.abs(ii - w / 2) < w * 0.17)
    c = np.where(txt[..., None], 235.0, c)
    roll = (np.abs(jj - (t * 5) % h) < 1)
    c = np.where(roll[..., None], c * 0.8, c)
    return np.concatenate([c, np.full((h, w, 1), 255.0)], axis=-1)


def cracks(w, h, seed):
    rng = np.random.default_rng(seed)
    mask = np.zeros((h, w), bool)
    cx, cy = w * 0.62, h * 0.38
    for k in range(9):
        ang = rng.uniform(0, 2 * np.pi)
        x, y = cx, cy
        for s in range(int(rng.uniform(10, 40))):
            ang += rng.normal(0, 0.25)
            x += np.cos(ang)
            y += np.sin(ang)
            if 0 <= int(x) < w and 0 <= int(y) < h:
                mask[int(y), int(x)] = True
    yy, xx = np.mgrid[0:h, 0:w]
    hole = np.hypot(xx - cx, (yy - cy) * 1.2) < 3.2
    return mask, hole


def broken_frames(w, h, seed):
    rng = np.random.default_rng(seed)
    crack, hole = cracks(w, h, seed)
    frames = []
    for t in range(16):
        noise = rng.uniform(0, 1, (h, w))
        base = 30 + noise * 120
        c = np.stack([base * 0.9, base, base * 1.05], axis=-1)
        band = rng.integers(0, h)
        c[max(0, band - 2):band + 2] = rng.choice([[200, 40, 200], [40, 200, 210], [230, 230, 230]])
        if t % 5 == 3:
            c = c * 0.25
        if t % 7 == 5:
            shift = rng.integers(2, 6)
            c = np.roll(c, shift, axis=1)
        dead = (np.abs(np.arange(w) - w * 0.2) < 1)[None, :].repeat(h, 0)
        c = np.where(dead[..., None], np.array([140.0, 0, 160]), c)
        c = np.where(crack[..., None], 225.0, c)
        c = np.where(hole[..., None], 6.0, c)
        frames.append(np.concatenate([c, np.full((h, w, 1), 255.0)], axis=-1))
    return frames


def desktop(w, h):
    jj, ii = np.mgrid[0:h, 0:w]
    c = np.stack([24 + 40 * jj / h, 96 + 30 * jj / h, 140 + 20 * jj / h], axis=-1)
    task = jj > h - 4
    c = np.where(task[..., None], np.array([30.0, 32, 40]), c)
    c = np.where((task & (ii < 4))[..., None], np.array([60.0, 160, 220]), c)
    win = (ii > w * 0.3) & (ii < w * 0.85) & (jj > h * 0.15) & (jj < h * 0.7)
    c = np.where(win[..., None], np.array([226.0, 228, 230]), c)
    c = np.where((win & (jj < h * 0.15 + 3))[..., None], np.array([52.0, 104, 178]), c)
    lines = win & (jj > h * 0.15 + 5) & ((jj % 3) == 0) & (ii < w * 0.8)
    c = np.where(lines[..., None], np.array([120.0, 124, 130]), c)
    icons = (ii % 8 < 4) & (ii < 10) & ((jj % 8) < 4) & (jj < h - 6) & (jj > 2)
    c = np.where(icons[..., None], np.array([236.0, 196, 70]), c)
    return np.concatenate([c, np.full((h, w, 1), 255.0)], axis=-1)


def screens():
    screen_tex('lcd_screen_off', [screen_off(64, 32, 1)], 64, 32)
    screen_tex('lcd_screen_on', [color_bars(64, 32, t) for t in range(8)], 64, 32)
    screen_tex('lcd_screen_broken', broken_frames(64, 32, 7), 64, 32)
    screen_tex('monitor_screen_off', [screen_off(48, 32, 2)], 48, 32)
    screen_tex('monitor_screen_on', [desktop(48, 32)], 48, 32)


def tv(state):
    plastic = M.solid((26, 26, 28), 0.05, seed=421)
    stand = M.steel((70, 72, 76), seed=422, dark=True)
    b = [Box((-2, 3.5, 7.2), (18, 15.5, 8.6), plastic)]
    b.append(Box((4, 5, 8.6), (12, 13, 9.6), plastic))
    b.append(Box((7, 1, 8.2), (9, 3.5, 9.4), stand))
    b.append(Box((3.5, 0, 6), (12.5, 1, 11), stand))
    s = Box((-1.3, 4.2, 7.1), (17.3, 14.8, 7.2), plastic, skip=('south', 'east', 'west', 'up', 'down'))
    s.overlay = {'north': ('screen', 'deadmeridian:block/lcd_screen_' + state)}
    if state != 'off':
        s.glow = True
    b.append(s)
    led = Box((15.6, 3.7, 7.1), (16.2, 4.0, 7.2), M.solid((220, 40, 30) if state == 'off' else (60, 220, 80), 0.02, seed=423))
    b.append(led)
    return b


def monitor(state):
    plastic = M.solid((34, 34, 36), 0.05, seed=431)
    keys = M.decal(M.solid((40, 40, 42), 0.05, seed=432), lambda f, c: M.paint_where(c, (f.name == 'up') & ((f.i % 2 == 1) & (f.j % 2 == 1)), (92, 92, 96)))
    b = [Box((2.5, 5, 9), (13.5, 13.5, 10.2), plastic)]
    b.append(Box((7, 1, 10), (9, 5, 11), plastic))
    b.append(Box((5, 0, 9), (11, 1, 13), plastic))
    s = Box((3.1, 5.6, 8.9), (12.9, 12.9, 9.0), plastic, skip=('south', 'east', 'west', 'up', 'down'))
    s.overlay = {'north': ('screen', 'deadmeridian:block/monitor_screen_' + state)}
    if state != 'off':
        s.glow = True
    b.append(s)
    b.append(Box((3, 0, 2.5), (13, 0.8, 6.5), keys))
    b.append(Box((14, 0, 3), (15.6, 0.7, 5.5), plastic))
    return b


def cash_register():
    body = M.painted((58, 60, 64), chip=0.1, seed=441)
    keys = M.decal(M.solid((200, 198, 190), 0.05, seed=442), lambda f, c: M.shade_where(c, ~((f.i % 3 != 0) & (f.j % 3 != 0)), 0.35))
    drawer = M.decal(M.painted((70, 72, 76), chip=0.12, seed=443), lambda f, c: M.paint_where(c, (f.name == 'north') & (np.abs(f.pos[..., 1] - 2.2) < 0.4) & (np.abs(f.pos[..., 0] - 8) < 2), (180, 180, 176)))
    lcd = M.decal(M.solid((60, 96, 52), 0.03, seed=444), lambda f, c: M.paint_where(c, (f.name == 'north') & (f.j % 3 == 1) & (f.i % 2 == 0) & (f.i > 2), (150, 220, 120)))
    b = [Box((1.5, 0, 2), (14.5, 4.5, 14), drawer)]
    b.append(Box((2, 4.5, 6), (14, 6.5, 13.5), body))
    b.append(Box((3, 5.2, 3), (13, 6.5, 7.5), keys, rot=('x', 22.5, (8, 5.2, 7.5))))
    b.append(Box((7, 6.5, 12), (9, 9.5, 13), body))
    b.append(Box((4, 9.5, 11), (12, 12.5, 12.6), body))
    b.append(Box((4.5, 10, 10.9), (11.5, 12, 11), lcd, skip=('south', 'east', 'west', 'up', 'down')))
    b.append(Box((11, 6.5, 8), (13.5, 8.5, 11), M.solid((224, 222, 214), 0.04, seed=445)))
    return b


def iv_stand():
    pole = M.steel((190, 192, 196), seed=451)
    wheel = M.rubber((30, 30, 32), seed=452)
    bag = M.decal(M.solid((214, 226, 220), 0.03, seed=453), lambda f, c: np.concatenate([np.where((f.pos[..., 1] < 25.5)[..., None], np.array([196.0, 70, 50]), c[..., :3]), np.full(c.shape[:2] + (1,), 220.0)], axis=-1))
    tube = M.solid((220, 220, 214), 0.03, seed=454)
    b = [Box((7.5, 1.5, 7.5), (8.5, 30, 8.5), pole)]
    b.append(Box((3, 1, 7.4), (13, 2, 8.6), pole))
    b.append(Box((7.4, 1, 3), (8.6, 2, 13), pole))
    for x, z in ((3, 8), (13, 8), (8, 3), (8, 13)):
        b.append(Box((x - 0.8, 0, z - 0.8), (x + 0.8, 1.2, z + 0.8), wheel))
    b.append(Box((4.5, 29.2, 7.7), (11.5, 29.8, 8.3), pole))
    b.append(Box((9.2, 22.5, 7.1), (11.6, 28.6, 8.9), bag))
    b.append(Box((10.1, 12, 7.8), (10.5, 22.5, 8.2), tube))
    return b


def wheel_ring(seed):
    def m(f):
        u, v = uv(f)
        d = np.hypot(u - 0.5, v - 0.5)
        ring = (d > 0.38) & (d < 0.5)
        spoke = (d < 0.4) & ((np.abs(u - 0.5) < 0.04) | (np.abs(v - 0.5) < 0.04) | (np.abs((u - 0.5) - (v - 0.5)) < 0.04) | (np.abs((u - 0.5) + (v - 0.5)) < 0.04))
        hub = d < 0.08
        tyre = M.C((30, 30, 32))
        metal = M.C((176, 180, 186)) * (0.9 + 0.2 * fbm3(f.pos, 0.5, seed))[..., None]
        rgb = np.where((d > 0.44)[..., None], tyre * np.ones_like(metal), metal)
        a = ring | spoke | hub
        return np.concatenate([rgb, np.where(a, 255.0, 0.0)[..., None]], axis=-1)
    return m


def wheelchair():
    frame = M.steel((168, 172, 178), seed=461)
    seat = M.fabric((36, 38, 42), seed=462)
    tyre = M.rubber((30, 30, 32), seed=463)
    b = []
    for x in (1.2, 14.0):
        w = Box((x, 0, 4), (x + 0.8, 12, 16), wheel_ring(464), skip=('north', 'south', 'up', 'down'))
        b.append(w)
    b.append(Box((2.5, 6, 5), (13.5, 7, 13), seat))
    b.append(Box((2.5, 7, 13), (13.5, 15, 13.8), seat))
    for x in (2.2, 13.0):
        b.append(Box((x, 2, 13.8), (x + 0.8, 17, 14.6), frame))
        b.append(Box((x, 9.5, 5), (x + 0.8, 10.3, 13.8), frame))
        b.append(Box((x, 6, 3.5), (x + 0.8, 6.8, 13.8), frame))
        b.append(Box((x, 2, 3.5), (x + 0.8, 6.8, 4.3), frame))
        b.append(Box((x - 0.2, 0, 2.6), (x + 1, 2, 4.6), tyre))
    for x in (2.2, 12.2):
        b.append(Box((x, 16.2, 14.6), (x + 1.6, 17, 16), M.rubber((26, 26, 28), seed=465)))
    b.append(Box((4, 1.5, 0.5), (12, 2.3, 3.5), frame))
    b.append(Box((4, 2.3, 3.3), (12, 6, 4), frame))
    return b


def blood_pool():
    return [flat((0, 0, 0), (16, 0.1, 16), blood_pool_mat(471, 1.25, 0.5, 0.5))]


def blood_splatter():
    def fn(f, u, v):
        n = fbm3(f.pos, 1.2, 481)
        r = np.hypot((u - 0.5), (v - 0.38) * 1.1)
        blot = (r + (n - 0.5) * 0.4) < 0.26
        rays = (np.cos(np.arctan2(v - 0.38, u - 0.5) * 11) > 0.85) & (r < 0.42) & (fbm3(f.pos, 0.4, 482) > 0.45)
        col = np.floor(u * 16)
        drip_len = 0.4 + 0.5 * rand2(col.astype(int), np.zeros_like(col, dtype=int), 483)
        drip = (rand2(col.astype(int), np.ones_like(col, dtype=int), 484) > 0.55) & (v > 0.38) & (v < drip_len + 0.38) & (np.abs(u - 0.5) < 0.32)
        a = blot | rays | drip
        rgb = M.C(BLOOD) * (0.7 + 0.45 * n)[..., None]
        return np.concatenate([rgb, np.where(a, 235.0, 0.0)[..., None]], axis=-1)
    return [Box((0, 0, 15.85), (16, 16, 16), plane_mat(fn), skip=('south', 'east', 'west', 'up', 'down'))]


def scattered_papers():
    def fn(f, u, v):
        a = np.zeros(u.shape, bool)
        shade = np.ones(u.shape)
        for k, (cx, cy, w, h) in enumerate(((0.3, 0.3, 0.18, 0.24), (0.62, 0.58, 0.2, 0.15), (0.45, 0.75, 0.16, 0.2), (0.74, 0.24, 0.15, 0.2), (0.2, 0.68, 0.14, 0.18))):
            r = (np.abs(u - cx) < w / 2) & (np.abs(v - cy) < h / 2)
            a |= r
            shade = np.where(r, 0.88 + 0.03 * k, shade)
            text = r & ((f.j % 2) == 0) & (np.abs(u - cx) < w / 2 - 0.03) & (np.abs(v - cy) < h / 2 - 0.04)
            shade = np.where(text, 0.62, shade)
        rgb = M.C((232, 228, 212)) * shade[..., None]
        stain = fbm3(f.pos, 1.0, 491) > 0.72
        rgb = np.where(stain[..., None], rgb * np.array([0.8, 0.7, 0.55]), rgb)
        return np.concatenate([rgb, np.where(a, 255.0, 0.0)[..., None]], axis=-1)
    return [flat((0, 0, 0), (16, 0.1, 16), plane_mat(fn))]


def bunk_bed(part):
    frame = M.painted((86, 92, 98), chip=0.15, seed=901)
    mattress = M.fabric((150, 152, 140), seed=902, weave=0.05, wrinkle=0.15)
    sheet = bloodied(M.fabric((176, 170, 150), seed=903, weave=0.05, wrinkle=0.15), 0.12, 904)
    pillow = M.fabric((206, 202, 190), seed=905)
    end = 0.5 if part == 'head' else 14.5
    b = []
    for x in (1.5, 13.5):
        b.append(Box((x, 0, end), (x + 1, 28, end + 1), frame))
    for y in (3, 17):
        b.append(Box((1.5, y, 0), (2.5, y + 1, 16), frame))
        b.append(Box((13.5, y, 0), (14.5, y + 1, 16), frame))
        b.append(Box((2.5, y, 0 if part == 'foot' else 1), (13.5, y + 2, 16 if part == 'head' else 15), mattress))
        b.append(Box((2.6, y + 2, 0 if part == 'foot' else 1.2), (13.4, y + 2.6, 16 if part == 'head' else 14.8), sheet))
        if part == 'head':
            b.append(Box((3.5, y + 2.6, 1.6), (12.5, y + 3.8, 5), pillow))
    b.append(Box((1.5, 27, end), (14.5, 28, end + 1), frame))
    b.append(Box((1.5, 8, end), (14.5, 9, end + 1), frame))
    if part == 'foot':
        for y in (6, 10, 14):
            b.append(Box((14.5, y, 9), (15.3, y + 0.8, 14), frame))
        b.append(Box((14.5, 4, 9), (15.3, 21, 9.8), frame))
        b.append(Box((14.5, 4, 13.2), (15.3, 21, 14), frame))
    return b


def steel_toilet():
    steel = M.steel((176, 180, 184), seed=911)
    dark = M.solid((40, 42, 44), 0.05, seed=912)
    b = [Box((3, 0, 6), (13, 6, 16), steel)]
    b.append(Box((2.5, 6, 4), (13.5, 7.5, 13), steel))
    b.append(Box((4, 6.6, 5.5), (12, 7.6, 11.5), dark))
    b.append(Box((3, 6, 13), (13, 13, 16), steel))
    b.append(Box((4, 13, 11), (12, 14, 16), steel))
    b.append(Box((5, 13.2, 12), (11, 14.2, 15), dark))
    b.append(Box((7.5, 14, 14.5), (8.5, 16, 15.5), steel))
    b.append(Box((7, 15.2, 12.5), (9, 15.8, 15.5), steel))
    return b


def security_camera():
    body = M.painted((214, 214, 208), chip=0.08, seed=921)
    dark = M.solid((34, 34, 36), 0.05, seed=922)
    b = [Box((6, 9, 14.5), (10, 13, 16), body)]
    b.append(Box((7.3, 10, 9), (8.7, 11.4, 14.5), body))
    b.append(Box((5.5, 7, 3), (10.5, 11, 11), body, rot=('x', -22.5, (8, 9, 10))))
    b.append(Box((5.5, 10.6, 2), (10.5, 11.4, 9), body, rot=('x', -22.5, (8, 9, 10))))
    b.append(Box((6.5, 7.8, 2.6), (9.5, 10.2, 3), dark, rot=('x', -22.5, (8, 9, 10))))
    led = Box((9.6, 7.6, 2.9), (10.2, 8.2, 3.1), M.solid((230, 30, 24), 0.02, seed=923), rot=('x', -22.5, (8, 9, 10)))
    led.glow = True
    b.append(led)
    return b


def searchlight(lit=True):
    frame = M.painted((70, 74, 70), chip=0.2, seed=931)
    drum = M.painted((96, 100, 92), chip=0.15, seed=932)
    lens = M.solid((255, 248, 222) if lit else (92, 96, 98), 0.03, seed=933)
    b = [Box((3, 0, 3), (13, 1.5, 13), frame)]
    b.append(Box((7, 1.5, 7), (9, 6, 9), frame))
    b.append(Box((3, 5, 7), (13, 6, 9), frame))
    for x in (3, 12):
        b.append(Box((x, 6, 7), (x + 1, 12, 9), frame))
    b.append(Box((4, 5.5, 2), (12, 13.5, 12), drum, rot=('x', 22.5, (8, 9.5, 8))))
    l = Box((4.6, 6.1, 1.8), (11.4, 12.9, 2), lens, rot=('x', 22.5, (8, 9.5, 8)), skip=('south', 'east', 'west', 'up', 'down'))
    l.glow = lit
    b.append(l)
    b.append(Box((4, 6, 1), (12, 13, 2), M.solid((50, 52, 50), 0.1, seed=934), rot=('x', 22.5, (8, 9.5, 8)), skip=('north', 'south')))
    b.append(Box((6, 13.5, 4), (10, 14.5, 9), frame, rot=('x', 22.5, (8, 9.5, 8))))
    return b


def tally_marks():
    def fn(f, u, v):
        a = np.zeros(u.shape, bool)
        cols = (f.i // 1)
        for g, (gx, gy) in enumerate(((0.12, 0.2), (0.45, 0.2), (0.12, 0.48), (0.45, 0.48), (0.12, 0.74), (0.62, 0.74))):
            for k in range(4):
                x = gx + k * 0.06
                a |= (np.abs(u - x) < 0.012) & (v > gy) & (v < gy + 0.16)
            slope = (u - gx + 0.02) * 0.55
            a |= (np.abs((v - gy - 0.15) + slope) < 0.016) & (u > gx - 0.02) & (u < gx + 0.24)
        stain = fbm3(f.pos, 1.0, 941) > 0.62
        rgb = np.where(a[..., None], np.array([214.0, 208, 196]) * (0.85 + 0.2 * fbm3(f.pos, 0.3, 942))[..., None], np.array([60.0, 54, 50]))
        return np.concatenate([rgb, np.where(a, 230.0, np.where(stain, 0.0, 0.0))[..., None]], axis=-1)
    b = Box((0, 0, 15.88), (16, 16, 16), plane_mat(fn), skip=('south', 'east', 'west', 'up', 'down'))
    return [b]



def plank_mat(seed, light=(150, 110, 70), dark=(112, 78, 48)):
    return M.wood(light, dark, axis=0, seed=seed)


def wooden_chair():
    wood = plank_mat(951)
    leg = M.wood((132, 96, 60), (98, 68, 40), axis=1, seed=952)
    b = [Box((2, 7, 2), (14, 8.5, 14), wood)]
    for x, z in ((2, 2), (12.5, 2), (2, 12.5), (12.5, 12.5)):
        b.append(Box((x, 0, z), (x + 1.5, 7, z + 1.5), leg))
    for x in (2, 12.5):
        b.append(Box((x, 8.5, 12.5), (x + 1.5, 21, 14), leg))
    for y in (12, 16.5, 19.5):
        b.append(Box((3.5, y, 12.8), (12.5, y + 1.8, 13.7), wood))
    b.append(Box((3.5, 3, 2.3), (12.5, 4, 3.2), leg))
    return b


def metal_chair():
    tube = M.steel((150, 154, 160), seed=961)
    shell = M.painted((60, 78, 104), chip=0.2, seed=962)
    b = [Box((2.5, 7, 2.5), (13.5, 8.2, 13.5), shell)]
    for x, z in ((2.5, 2.5), (12.5, 2.5), (2.5, 12.5), (12.5, 12.5)):
        b.append(Box((x, 0, z), (x + 1, 7, z + 1), tube))
    for x in (2.5, 12.5):
        b.append(Box((x, 8.2, 12.5), (x + 1, 19, 13.5), tube))
    b.append(Box((3, 12, 12.6), (13, 18.5, 13.6), shell, rot=('x', 22.5, (8, 12, 13))))
    b.append(Box((3, 0.5, 2.5), (13, 1.3, 3.3), tube))
    b.append(Box((3, 0.5, 12.7), (13, 1.3, 13.5), tube))
    return b


def stool():
    wood = plank_mat(971)
    leg = M.wood((132, 96, 60), (98, 68, 40), axis=1, seed=972)
    b = [Box((3, 9, 3), (13, 10.5, 13), wood)]
    for x, z in ((3.5, 3.5), (11, 3.5), (3.5, 11), (11, 11)):
        b.append(Box((x, 0, z), (x + 1.5, 9, z + 1.5), leg))
    b.append(Box((5, 4, 4), (11, 4.8, 4.8), leg))
    b.append(Box((5, 4, 11.2), (11, 4.8, 12), leg))
    b.append(Box((4, 5, 5), (4.8, 5.8, 11), leg))
    b.append(Box((11.2, 5, 5), (12, 5.8, 11), leg))
    return b


def wooden_bench():
    wood = plank_mat(981, (156, 112, 70), (118, 80, 48))
    iron = M.painted((40, 42, 40), chip=0.15, seed=982)
    b = []
    for z in (3, 5.6, 8.2, 10.8):
        b.append(Box((0, 7, z), (16, 8.2, z + 2.2), wood))
    for y in (11, 14, 17):
        b.append(Box((0, y, 12.6), (16, y + 2.2, 13.8), wood, rot=('x', 22.5, (8, 8, 13))))
    for x in (2, 13):
        b.append(Box((x, 0, 3.5), (x + 1, 7, 4.5), iron))
        b.append(Box((x, 0, 11.5), (x + 1, 7, 12.5), iron))
        b.append(Box((x, 7, 12.5), (x + 1, 19, 13.5), iron, rot=('x', 22.5, (8, 8, 13))))
        b.append(Box((x, 1.5, 4.5), (x + 1, 2.3, 11.5), iron))
    return b


def metal_bench():
    steel = M.rust_over(M.painted((92, 100, 104), chip=0.25, seed=991), 0.2, seed=992)
    b = [Box((0, 7, 4), (16, 8.4, 12), steel)]
    for x in (2, 13):
        b.append(Box((x, 0, 4.5), (x + 1, 7, 5.5), steel))
        b.append(Box((x, 0, 10.5), (x + 1, 7, 11.5), steel))
        b.append(Box((x, 0, 5.5), (x + 1, 1, 10.5), steel))
    return b


def metal_table():
    top = M.rust_over(M.steel((170, 174, 178), seed=1001), 0.15, seed=1002)
    leg = M.painted((70, 74, 78), chip=0.2, seed=1003)
    b = [Box((0, 14, 0), (16, 15, 16), top)]
    b.append(Box((6.5, 1, 6.5), (9.5, 14, 9.5), leg))
    b.append(Box((3, 0, 3), (13, 1, 13), leg))
    return b


def wooden_table():
    wood = plank_mat(1011, (160, 118, 76), (120, 84, 52))
    leg = M.wood((132, 96, 60), (98, 68, 40), axis=1, seed=1012)
    b = [Box((0, 14, 0), (16, 15.5, 16), wood)]
    for x, z in ((1, 1), (13.5, 1), (1, 13.5), (13.5, 13.5)):
        b.append(Box((x, 0, z), (x + 1.5, 14, z + 1.5), leg))
    return b


def table_top(wooden):
    if wooden:
        mat = M.decal(plank_mat(1011, (160, 118, 76), (120, 84, 52)), lambda f, c: M.shade_where(c, (f.pos[..., 2] % 4 < 0.5) & (f.name == 'up'), 0.72))
        return [Box((0, 14, 0), (16, 15.5, 16), mat)]
    return [Box((0, 14, 0), (16, 15, 16), M.rust_over(M.steel((170, 174, 178), seed=1001), 0.15, seed=1002))]


def table_apron(wooden):
    if wooden:
        return [Box((0, 12.5, 1.2), (16, 14, 2.2), M.wood((132, 96, 60), (98, 68, 40), axis=0, seed=1013))]
    return [Box((0, 13, 1.4), (16, 14, 2.2), M.painted((70, 74, 78), chip=0.2, seed=1004))]


def table_leg(wooden):
    if wooden:
        return [Box((1, 0, 1), (2.5, 14, 2.5), M.wood((132, 96, 60), (98, 68, 40), axis=1, seed=1012))]
    leg = M.painted((70, 74, 78), chip=0.2, seed=1003)
    return [Box((1.2, 0.8, 1.2), (2.4, 14, 2.4), leg), Box((0.9, 0, 0.9), (2.7, 0.8, 2.7), M.rubber(seed=1005))]


def table_pedestal():
    leg = M.painted((70, 74, 78), chip=0.2, seed=1003)
    return [Box((6.5, 1, 6.5), (9.5, 14, 9.5), leg), Box((3, 0, 3), (13, 1, 13), leg)]


def armchair():
    leather = M.decal(M.fabric((112, 62, 38), seed=1021, weave=0.02, wrinkle=0.2), lambda f, c: M.shade_where(c, fbm3(f.pos, 0.9, 1022) > 0.7, 0.75))
    cushion = M.fabric((124, 70, 44), seed=1023, weave=0.02, wrinkle=0.18)
    foot = M.wood((70, 46, 30), (50, 32, 20), axis=1, seed=1024)
    b = [Box((1, 2, 1), (15, 7, 15), leather)]
    b.append(Box((3, 7, 1.5), (13, 9.5, 12.5), cushion))
    b.append(Box((1, 7, 12.5), (15, 20, 15.5), leather))
    b.append(Box((3, 9.5, 11), (13, 18, 12.5), cushion))
    for x in (1, 13):
        b.append(Box((x, 7, 1), (x + 2, 12.5, 12.5), leather))
    for x, z in ((1.5, 1.5), (13, 1.5), (1.5, 13.5), (13, 13.5)):
        b.append(Box((x, 0, z), (x + 1.5, 2, z + 1.5), foot))
    return b


def office_chair():
    plastic = M.solid((30, 30, 32), 0.05, seed=1031)
    fabric = M.fabric((44, 46, 52), seed=1032)
    chrome = M.steel((180, 184, 190), seed=1033)
    b = [Box((7.3, 1, 2), (8.7, 2, 14), plastic), Box((2, 1, 7.3), (14, 2, 8.7), plastic)]
    b.append(Box((7.3, 1, 2), (8.7, 2, 14), plastic, rot=('y', 45, (8, 1.5, 8))))
    for x, z in ((8, 2.5), (8, 13.5), (2.5, 8), (13.5, 8)):
        b.append(Box((x - 0.8, 0, z - 0.8), (x + 0.8, 1, z + 0.8), plastic))
    b.append(Box((7.3, 2, 7.3), (8.7, 8, 8.7), chrome))
    b.append(Box((3, 8, 3), (13, 10, 13), fabric))
    b.append(Box((3.5, 10, 12), (12.5, 23, 13.5), fabric, rot=('x', 22.5, (8, 10, 13))))
    b.append(Box((7, 8.5, 12.6), (9, 12, 13.6), plastic))
    for x in (2, 13):
        b.append(Box((x, 10, 6), (x + 1, 13, 7), plastic))
        b.append(Box((x - 0.2, 13, 4), (x + 1.2, 13.8, 10), plastic))
    return b


MODELS = {
    'ceiling_lamp': (lambda: lamp(True), 'solid', 1),
    'ceiling_lamp_off': (lambda: lamp(False), 'solid', 1),
    'stretcher_head': (lambda: stretcher('head'), 'solid', 1),
    'stretcher_foot': (lambda: stretcher('foot'), 'solid', 1),
    'lcd_tv': (lambda: tv('off'), 'solid', 1),
    'lcd_tv_on': (lambda: tv('on'), 'solid', 1),
    'broken_lcd_tv': (lambda: tv('broken'), 'solid', 1),
    'computer_monitor': (lambda: monitor('off'), 'solid', 2),
    'computer_monitor_on': (lambda: monitor('on'), 'solid', 2),
    'cash_register': (cash_register, 'solid', 2),
    'iv_stand': (iv_stand, 'cutout', 2),
    'wheelchair': (wheelchair, 'cutout', 2),
    'blood_pool': (blood_pool, 'cutout', 2),
    'blood_splatter': (blood_splatter, 'cutout', 2),
    'scattered_papers': (scattered_papers, 'cutout', 2),
    'bunk_bed_head': (lambda: bunk_bed('head'), 'solid', 1),
    'bunk_bed_foot': (lambda: bunk_bed('foot'), 'solid', 1),
    'steel_toilet': (steel_toilet, 'solid', 2),
    'security_camera': (security_camera, 'solid', 2),
    'searchlight': (searchlight, 'solid', 2),
    'searchlight_off': (lambda: searchlight(False), 'solid', 2),
    'tally_marks': (tally_marks, 'cutout', 2),
    'wooden_chair': (wooden_chair, 'solid', 2),
    'metal_chair': (metal_chair, 'solid', 2),
    'stool': (stool, 'solid', 2),
    'wooden_bench': (wooden_bench, 'solid', 2),
    'metal_bench': (metal_bench, 'solid', 2),
    'metal_table': (metal_table, 'solid', 2),
    'wooden_table': (wooden_table, 'solid', 2),
    'armchair': (armchair, 'solid', 2),
    'office_chair': (office_chair, 'solid', 2),
    'metal_table_pedestal': (table_pedestal, 'solid', 2),
}
for _w, _n in ((True, 'wooden_table'), (False, 'metal_table')):
    MODELS[_n + '_top'] = ((lambda w=_w: table_top(w)), 'solid', 2)
    MODELS[_n + '_apron'] = ((lambda w=_w: table_apron(w)), 'solid', 2)
    MODELS[_n + '_leg'] = ((lambda w=_w: table_leg(w)), 'solid', 2)
for _n, _f in list(CORPSES.items()) + list(ANIMALS.items()):
    MODELS[_n] = (_f, 'cutout', 1)
MODELS.update(SD.MODELS)
MODELS.update(CD.MODELS)
MODELS.update(MG.MODELS)
for _k in (1, 2, 3, 4):
    MODELS['blood_pool_%d' % _k] = ((lambda k=_k: pool_variant(k)), 'cutout', 2)
for _k in (1, 2, 3):
    MODELS['blood_splatter_%d' % _k] = ((lambda k=_k: splatter_variant(k)), 'cutout', 2)
WRITINGS = ['blood_writing_help', 'blood_writing_stay_away', 'blood_writing_infected', 'blood_writing_do_not_open', 'blood_writing_evacuated',
            'blood_writing_no_way_out', 'blood_writing_run']


def build_model(name):
    fn, render, density = MODELS[name]
    boxes = fn()
    extra = {'parent': 'minecraft:block/block', 'ambientocclusion': False}
    if render != 'solid':
        extra['render_type'] = 'minecraft:' + render
    model, faces, size = build(name, boxes, None, model_dir=os.path.join(ASSETS, 'models/block'),
                               tex_dir=os.path.join(ASSETS, 'textures/block'), tex_ref='deadmeridian:block/' + name,
                               display=False, extra=extra, density=density)
    preview(name, faces)
    return model


def horizontal_variants(model, extra=''):
    return {('facing=%s' % d) + extra: dict({'model': model}, **({'y': r} if r else {})) for d, r in HORIZONTAL.items()}


SIMPLE = ['cash_register', 'iv_stand', 'wheelchair', 'scattered_papers', 'broken_lcd_tv', 'steel_toilet', 'security_camera', 'tally_marks',
          'wooden_chair', 'metal_chair', 'stool', 'wooden_bench', 'metal_bench', 'armchair', 'office_chair', 'dead_chicken', 'dead_chicken_torn'] + SD.SIMPLE + CD.SIMPLE
LYING = [(0, 0, 0), (0, 0, -1)]
SITTING = [(0, 0, 0), (0, 1, 0)]
BIG = [(0, 0, 0), (1, 0, 0), (0, 0, -1)]
FOOTPRINTS = {n: (SITTING if n in ('corpse_sitting', 'corpse_slumped_doctor', 'corpse_inmate', 'corpse_hazmat', 'corpse_soldier_sitting')
                  else BIG if n.startswith(('dead_cow', 'dead_sheep')) else LYING)
              for n in list(CORPSES) + list(ANIMALS) if not n.startswith('dead_chicken')}
WRITING_PARTS = 6
RANDOM = {'blood_pool': ['blood_pool_%d' % k for k in (1, 2, 3, 4)], 'blood_splatter': ['blood_splatter_%d' % k for k in (1, 2, 3)]}
CRAFTABLE = ['keycard_reader', 'basketball_hoop', 'sofa', 'bathtub', 'ceiling_lamp', 'stretcher', 'cash_register', 'lcd_tv', 'computer_monitor', 'iv_stand', 'wheelchair', 'scattered_papers',
             'bunk_bed', 'steel_toilet', 'security_camera', 'searchlight', 'wooden_chair', 'metal_chair', 'stool', 'wooden_bench',
             'metal_bench', 'metal_table', 'wooden_table', 'armchair', 'office_chair'] + [n for n in SD.SIMPLE + SD.TALL + ['military_cot'] if not n.startswith('specimen')]
ALL = SIMPLE + list(FOOTPRINTS) + ['searchlight', 'keycard_reader', 'sofa'] + SD.TALL + CD.TALL + ['military_cot', 'metal_table', 'wooden_table', 'ceiling_lamp', 'flickering_lamp', 'stretcher', 'bunk_bed', 'lcd_tv', 'computer_monitor', 'blood_pool', 'blood_splatter'] + WRITINGS


def part_variants(model, parts):
    v = {}
    for i in range(parts):
        v.update(horizontal_variants(model, ',part=%d' % i))
    return v


def multipart(name, boxes, cells, dims, offset=(1, 0, 1)):
    from vehicles import bake, split
    elements, faces, size = bake(name, boxes, sub='decor')
    split_cells = split(elements, dims)
    tex = 'deadmeridian:block/decor/' + name
    mdir = os.path.join(ASSETS, 'models/block', name)
    os.makedirs(mdir, exist_ok=True)
    v = {}
    for p, (cx, cy, cz) in enumerate(cells):
        model = {'parent': 'minecraft:block/block', 'ambientocclusion': False, 'render_type': 'minecraft:cutout',
                 'textures': {'0': tex, 'particle': tex}, 'elements': split_cells.get((cx + offset[0], cy + offset[1], cz + offset[2]), [])}
        write(os.path.join(mdir, '%d.json' % p), model)
        v.update(horizontal_variants('deadmeridian:block/%s/%d' % (name, p), ',part=%d' % p))
    write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': v})
    lo = [min(e['from'][i] for e in elements) for i in range(3)]
    hi = [max(e['to'][i] for e in elements) for i in range(3)]
    scale = min(0.5, 46.0 / max(h - l for l, h in zip(lo, hi)))
    shift = [8 - (l + h) / 2 * scale for l, h in zip(lo, hi)]
    small = []
    for el in elements:
        e = {'from': [el['from'][i] * scale + shift[i] for i in range(3)], 'to': [el['to'][i] * scale + shift[i] for i in range(3)],
             'faces': {n: {'uv': uv, 'texture': '#0'} for n, uv in el['faces'].items()}}
        if 'rotation' in el:
            r = el['rotation']
            e['rotation'] = dict(r, origin=[r['origin'][i] * scale + shift[i] for i in range(3)])
        small.append(e)
    write(os.path.join(ASSETS, 'models/block', name + '_item.json'), {'parent': 'minecraft:block/block', 'render_type': 'minecraft:cutout',
                                                                     'textures': {'0': tex, 'particle': tex}, 'elements': small})
    write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': 'deadmeridian:block/%s_item' % name, 'display': {'gui': gui_display(name + '_item')}})


def worn(name, boxes):
    from vehicles import bake
    elements, faces, size = bake(name, boxes, sub='worn')
    tex = 'deadmeridian:block/worn/' + name
    for el in elements:
        el['faces'] = {n: {'uv': uv, 'texture': '#0'} for n, uv in el['faces'].items()}
    write(os.path.join(ASSETS, 'models/block/worn', name + '.json'), {'textures': {'0': tex, 'particle': tex}, 'elements': elements})


def hoop():
    worn('night_vision_up', SD.goggles(False))
    worn('night_vision_down', SD.goggles(True))
    worn('geiger_counter', SD.geiger_worn())
    write(os.path.join(ASSETS, 'models/item/night_vision_goggles.json'), {'parent': 'deadmeridian:block/worn/night_vision_down',
                                                                          'display': {'gui': gui_display('worn/night_vision_down'),
                                                                                      'ground': {'scale': [0.5, 0.5, 0.5]},
                                                                                      'thirdperson_righthand': {'scale': [0.5, 0.5, 0.5]},
                                                                                      'firstperson_righthand': {'scale': [0.5, 0.5, 0.5]}}})
    multipart('basketball_hoop', SD.basketball_hoop(), SD.HOOP_CELLS, (3, 4, 2))
    multipart('missile', SD.missile(), SD.MISSILE_CELLS, (3, 15, 3))
    multipart('bathtub', SD.bathtub(), SD.BATHTUB_CELLS, (3, 1, 2))
    for name, fn, cells, dims, offset in CD.multiparts():
        multipart(name, fn(), cells, dims, offset)


def gui_display(model_name):
    from core import rot_xyz
    els = json.load(open(os.path.join(ASSETS, 'models/block', model_name + '.json')))['elements']
    lo = np.min([e['from'] for e in els], axis=0)
    hi = np.max([e['to'] for e in els], axis=0)
    corners = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) / 16 - 0.5
    rot = [30, 225, 0]
    R = rot_xyz(rot)
    proj = (R @ corners.T).T
    extent = max(np.ptp(proj[:, 0]), np.ptp(proj[:, 1]))
    scale = min(0.625, 1.02 / extent)
    center = ((lo + hi) / 2) / 16 - 0.5
    t = -(R @ (scale * center)) * 16
    return {'rotation': rot, 'translation': [round(t[0], 2), round(t[1], 2), 0], 'scale': [round(scale, 3)] * 3}


def blockstates():
    bs = os.path.join(ASSETS, 'blockstates')
    for name in SIMPLE:
        write(os.path.join(bs, name + '.json'), {'variants': horizontal_variants('deadmeridian:block/' + name)})
    for name, cells in FOOTPRINTS.items():
        write(os.path.join(ASSETS, 'models/block', name + '_part.json'), {'textures': {'particle': 'deadmeridian:block/' + name}, 'elements': []})
        v = {}
        for i in range(len(cells)):
            v.update(horizontal_variants('deadmeridian:block/' + name + ('' if i == 0 else '_part'), ',part=%d' % i))
        write(os.path.join(bs, name + '.json'), {'variants': v})
    v = {}
    for lit in ('true', 'false'):
        v.update(horizontal_variants('deadmeridian:block/searchlight' + ('' if lit == 'true' else '_off'), ',lit=' + lit))
    write(os.path.join(bs, 'searchlight.json'), {'variants': v})
    v = {}
    for powered in ('true', 'false'):
        v.update(horizontal_variants('deadmeridian:block/keycard_reader' + ('_on' if powered == 'true' else ''), ',powered=' + powered))
    write(os.path.join(bs, 'keycard_reader.json'), {'variants': v})
    hoop()
    for name, models in RANDOM.items():
        spins = [0, 90, 180, 270] if name == 'blood_pool' else [0]
        v = {}
        for d, r in HORIZONTAL.items():
            v['facing=%s' % d] = [dict({'model': 'deadmeridian:block/' + m}, **({'y': (r + s) % 360} if (r + s) % 360 else {})) for m in models for s in spins]
        write(os.path.join(bs, name + '.json'), {'variants': v})
    corners = [('north', 'west', 0), ('north', 'east', 90), ('south', 'east', 180), ('south', 'west', 270)]
    sides = ['north', 'east', 'south', 'west']
    for name in ('wooden_table', 'metal_table'):
        m = 'deadmeridian:block/' + name
        parts = [{'apply': {'model': m + '_top'}}]
        for d, r in HORIZONTAL.items():
            parts.append({'when': {d: 'false'}, 'apply': dict({'model': m + '_apron'}, **({'y': r} if r else {}))})
        for a, b, r in corners:
            leg = dict({'model': m + '_leg'}, **({'y': r} if r else {}))
            if name == 'wooden_table':
                parts.append({'when': {a: 'false', b: 'false'}, 'apply': leg})
            else:
                others = [d for d in sides if d not in (a, b)]
                parts.append({'when': {'OR': [{a: 'false', b: 'false', o: 'true'} for o in others]}, 'apply': leg})
        if name == 'metal_table':
            parts.append({'when': {d: 'false' for d in sides}, 'apply': {'model': m + '_pedestal'}})
        write(os.path.join(bs, name + '.json'), {'multipart': parts})
    write(os.path.join(ASSETS, 'models/block/blood_writing.json'), {'textures': {'particle': 'deadmeridian:block/blood_pool_1'}, 'elements': []})
    write(os.path.join(ASSETS, 'models/item/blood_writing.json'), {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'deadmeridian:item/blood_writing'}})
    for name in WRITINGS:
        write(os.path.join(bs, name + '.json'), {'variants': part_variants('deadmeridian:block/blood_writing', WRITING_PARTS)})
    write(os.path.join(ASSETS, 'models/block/chalkboard.json'), {'textures': {'particle': 'minecraft:block/stripped_oak_log'}, 'elements': []})
    write(os.path.join(bs, 'chalkboard.json'), {'variants': part_variants('deadmeridian:block/chalkboard', WRITING_PARTS)})
    write(os.path.join(ASSETS, 'models/item/chalkboard.json'), {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'deadmeridian:item/chalkboard'}})
    board = Image.open(os.path.join(ASSETS, 'textures/block/writing/chalkboard_en.png')).convert('RGBA').resize((32, 16), Image.LANCZOS)
    icon = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    icon.paste(board, (0, 8))
    icon.save(os.path.join(ASSETS, 'textures/item/chalkboard.png'))
    write(os.path.join(bs, 'ceiling_lamp.json'), {'variants': horizontal_variants('deadmeridian:block/ceiling_lamp')})
    v = {}
    for lit in ('true', 'false'):
        v.update(horizontal_variants('deadmeridian:block/ceiling_lamp' + ('' if lit == 'true' else '_off'), ',lit=' + lit))
    write(os.path.join(bs, 'flickering_lamp.json'), {'variants': v})
    for name in ('lcd_tv', 'computer_monitor'):
        v = {}
        for lit in ('true', 'false'):
            v.update(horizontal_variants('deadmeridian:block/' + name + ('_on' if lit == 'true' else ''), ',lit=' + lit))
        write(os.path.join(bs, name + '.json'), {'variants': v})
    for name in SD.TALL + CD.TALL:
        write(os.path.join(ASSETS, 'models/block', name + '_top.json'), {'textures': {'particle': 'deadmeridian:block/' + name}, 'elements': []})
        v = {}
        for half in ('lower', 'upper'):
            v.update(horizontal_variants('deadmeridian:block/' + name + ('' if half == 'lower' else '_top'), ',half=' + half))
        write(os.path.join(bs, name + '.json'), {'variants': v})
    sofa = 'deadmeridian:block/sofa'
    parts = []
    for d, r in HORIZONTAL.items():
        rot = {'y': r} if r else {}
        parts.append({'when': {'facing': d}, 'apply': dict({'model': sofa}, **rot)})
        for side in ('left', 'right'):
            parts.append({'when': {'facing': d, side: 'false'}, 'apply': dict({'model': '%s_arm_%s' % (sofa, side)}, **rot)})
    write(os.path.join(bs, 'sofa.json'), {'multipart': parts})
    for name in ('stretcher', 'bunk_bed', 'military_cot'):
        v = {}
        for part in ('head', 'foot'):
            v.update(horizontal_variants('deadmeridian:block/%s_%s' % (name, part), ',part=' + part))
        write(os.path.join(bs, name + '.json'), {'variants': v})
    items = os.path.join(ASSETS, 'models/item')
    for name in ALL:
        parent = {'flickering_lamp': 'ceiling_lamp', 'stretcher': 'stretcher_head', 'bunk_bed': 'bunk_bed_head', 'military_cot': 'military_cot_head', 'blood_pool': 'blood_pool_1', 'blood_splatter': 'blood_splatter_1'}.get(name, 'blood_writing' if name in WRITINGS else name)
        if name in WRITINGS:
            write(os.path.join(items, name + '.json'), {'parent': 'deadmeridian:item/blood_writing'})
            continue
        write(os.path.join(items, name + '.json'), {'parent': 'deadmeridian:block/' + parent, 'display': {'gui': gui_display(parent)}})
    for name in CRAFTABLE + ['chalkboard'] + CD.DROPS:
        pool = {'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': 'deadmeridian:' + name}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}
        if name in ('stretcher', 'bunk_bed', 'military_cot'):
            pool['entries'][0]['conditions'] = [{'condition': 'minecraft:block_state_property', 'block': 'deadmeridian:' + name, 'properties': {'part': 'head'}}]
        write(os.path.join(DATA, 'deadmeridian/loot_table/blocks', name + '.json'), {'type': 'minecraft:block', 'pools': [pool]})
    for name in list(CORPSES) + list(ANIMALS):
        write(os.path.join(DATA, 'deadmeridian/loot_table/blocks', name + '.json'), {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [{
            'type': 'minecraft:item', 'name': 'minecraft:rotten_flesh', 'functions': [
                {'function': 'minecraft:set_count', 'count': {'type': 'minecraft:uniform', 'min': 1, 'max': 3 if name.startswith('corpse') or name == 'body_bag' else 2}},
                {'function': 'minecraft:explosion_decay'}]}]}]})
    write(os.path.join(DATA, 'minecraft/tags/block/mineable/pickaxe.json'), {'replace': False, 'values': ['deadmeridian:' + n for n in
          ['barbed_wire', 'bear_trap', 'spiked_barrel', 'concrete_barrier', 'ceiling_lamp', 'flickering_lamp', 'stretcher', 'cash_register',
           'lcd_tv', 'broken_lcd_tv', 'computer_monitor', 'iv_stand', 'wheelchair', 'bunk_bed', 'steel_toilet', 'security_camera', 'searchlight',
           'metal_chair', 'metal_bench', 'metal_table', 'office_chair'] + VEHICLE_NAMES + SD.PICKAXE + MG.PICKAXE + [n for n in CD.DROPS if n not in CD.SOFT]]})
    write(os.path.join(DATA, 'minecraft/tags/block/mineable/axe.json'), {'replace': False, 'values': ['deadmeridian:' + n for n in
          ['wooden_barricade', 'wooden_chair', 'stool', 'wooden_bench', 'wooden_table', 'armchair', 'chalkboard'] + SD.AXE + CD.SOFT]})


RECIPES = {
    'ceiling_lamp': (['NRN', 'GSG'], {'N': 'minecraft:iron_nugget', 'R': 'minecraft:redstone', 'G': 'minecraft:glass_pane', 'S': 'minecraft:glowstone_dust'}, 2),
    'stretcher': (['WWW', 'III', 'N N'], {'W': 'minecraft:white_wool', 'I': 'minecraft:iron_ingot', 'N': 'minecraft:iron_nugget'}, 1),
    'cash_register': (['BBB', 'IRI', 'SSS'], {'B': 'minecraft:stone_button', 'I': 'minecraft:iron_ingot', 'R': 'minecraft:redstone', 'S': 'minecraft:smooth_stone_slab'}, 1),
    'lcd_tv': (['CCC', 'CGC', 'IRI'], {'C': 'minecraft:black_concrete', 'G': 'minecraft:glass_pane', 'I': 'minecraft:iron_ingot', 'R': 'minecraft:redstone'}, 1),
    'computer_monitor': (['CGC', 'CRC', ' I '], {'C': 'minecraft:black_concrete', 'G': 'minecraft:glass_pane', 'R': 'minecraft:redstone', 'I': 'minecraft:iron_ingot'}, 1),
    'iv_stand': (['NBN', ' I ', ' I '], {'N': 'minecraft:iron_nugget', 'B': 'minecraft:glass_bottle', 'I': 'minecraft:iron_ingot'}, 1),
    'wheelchair': (['I  ', 'ILI', 'III'], {'I': 'minecraft:iron_ingot', 'L': 'minecraft:black_wool'}, 1),
    'scattered_papers': (['PPP'], {'P': 'minecraft:paper'}, 2),
    'bunk_bed': (['I I', 'WIW', 'WIW'], {'I': 'minecraft:iron_ingot', 'W': 'minecraft:gray_wool'}, 1),
    'steel_toilet': (['I  ', 'IBI', 'III'], {'I': 'minecraft:iron_ingot', 'B': 'minecraft:bucket'}, 1),
    'security_camera': (['III', 'GRI', ' N '], {'I': 'minecraft:iron_ingot', 'G': 'minecraft:glass_pane', 'R': 'minecraft:redstone', 'N': 'minecraft:iron_nugget'}, 1),
    'searchlight': (['IGI', 'ILI', ' I '], {'I': 'minecraft:iron_ingot', 'G': 'minecraft:glass', 'L': 'minecraft:glowstone'}, 1),
    'wooden_chair': (['P  ', 'PPP', 'S S'], {'P': '#minecraft:planks', 'S': 'minecraft:stick'}, 2),
    'metal_chair': (['N  ', 'III', 'N N'], {'N': 'minecraft:iron_nugget', 'I': 'minecraft:iron_ingot'}, 2),
    'stool': (['WWW', 'S S'], {'W': '#minecraft:wooden_slabs', 'S': 'minecraft:stick'}, 2),
    'wooden_bench': (['W  ', 'WWW', 'S S'], {'W': '#minecraft:wooden_slabs', 'S': 'minecraft:stick'}, 2),
    'metal_bench': (['III', 'N N'], {'I': 'minecraft:iron_ingot', 'N': 'minecraft:iron_nugget'}, 3),
    'metal_table': (['SSS', 'I I', 'I I'], {'S': 'minecraft:smooth_stone_slab', 'I': 'minecraft:iron_ingot'}, 1),
    'wooden_table': (['PPP', 'S S', 'S S'], {'P': '#minecraft:planks', 'S': 'minecraft:stick'}, 1),
    'armchair': (['W  ', 'WWW', 'P P'], {'W': '#minecraft:wool', 'P': '#minecraft:planks'}, 1),
    'office_chair': (['W  ', 'WWW', 'NIN'], {'W': 'minecraft:black_wool', 'I': 'minecraft:iron_ingot', 'N': 'minecraft:iron_nugget'}, 1),
}


VEHICLE_NAMES = ['sedan_blue', 'sedan_burnt', 'sedan_crashed', 'police_car', 'taxi', 'hatchback_stripped', 'hatchback_overgrown', 'suv_black',
                 'suv_black_burnt', 'offroad_tan', 'offroad_flipped', 'ambulance', 'truck_cab', 'school_bus', 'school_bus_burnt', 'city_bus',
                 'city_bus_wrecked', 'prison_bus', 'military_truck', 'military_jeep', 'helicopter_wreck', 'garbage_truck', 'wheel_loader']


def recipes():
    for name, (pattern, keys, count) in list(RECIPES.items()) + list(SD.RECIPES.items()):
        write(os.path.join(DATA, 'deadmeridian/recipe', name + '.json'), {
            'type': 'minecraft:crafting_shaped', 'category': 'building', 'pattern': pattern,
            'key': {k: ({'tag': v[1:]} if v.startswith('#') else {'item': v}) for k, v in keys.items()}, 'result': {'id': 'deadmeridian:' + name, 'count': count}})


if __name__ == '__main__':
    names = sys.argv[1:] or list(MODELS)
    screens()
    for n in names:
        build_model(n)
        print(n)
    blockstates()
    recipes()
