import os
import numpy as np
from PIL import Image

OUT = 'res/assets/deadmeridian/textures/gui/bossbar'
FW, FH = 206, 16
BX, BY, BW, BH = 12, 5, 182, 6


def noise(w, h, seed, cell=4):
    rng = np.random.default_rng(seed)
    g = rng.random((h // cell + 2, w // cell + 2))
    ys, xs = np.mgrid[0:h, 0:w] / cell
    y0, x0 = ys.astype(int), xs.astype(int)
    fy, fx = ys - y0, xs - x0
    a = g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx
    b = g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx
    return a * (1 - fy) + b * fy


def tile_noise(w, h, seed, cell=4):
    n = noise(w * 2, h, seed, cell)
    t = np.linspace(0, 1, w)[None, :]
    return n[:, :w] * (1 - t) + n[:, w:] * t


def rgba(c, a=255):
    out = np.zeros(c.shape[:2] + (4,), np.uint8)
    out[..., :3] = np.clip(c, 0, 255)
    out[..., 3] = a
    return out


def frame_mask():
    m = np.zeros((FH, FW), bool)
    m[1:FH - 1, 3:FW - 3] = True
    m[3:FH - 3, 0:FW] = True
    return m


def sheet(frame, fill, empty, name):
    img = np.zeros((32, 256, 4), np.uint8)
    img[0:FH, 0:FW] = frame
    img[16:22, 0:256] = np.tile(fill, (1, 4, 1))
    img[24:30, 0:BW] = empty
    Image.fromarray(img, 'RGBA').save(os.path.join(OUT, name + '.png'))


def base_frame(col, seed, var=0.25):
    n = noise(FW, FH, seed, 3)
    c = np.array(col, float)[None, None, :] * (1 - var / 2 + var * n)[..., None]
    shade = np.linspace(1.15, 0.8, FH)[:, None, None]
    c = c * shade
    f = rgba(c)
    f[..., 3] = np.where(frame_mask(), 255, 0)
    f[BY - 1:BY + BH + 1, BX - 1:BX + BW + 1, :3] = (14, 12, 12)
    return f, c


def outline(f, color=(10, 10, 10)):
    a = f[..., 3] > 0
    edge = a & ~(np.roll(a, 1, 0) & np.roll(a, -1, 0) & np.roll(a, 1, 1) & np.roll(a, -1, 1))
    edge[0, :] |= a[0, :]
    edge[-1, :] |= a[-1, :]
    f[edge, :3] = color
    return f


def meltdown():
    f, c = base_frame((40, 40, 36), 11)
    xs = np.arange(FW)[None, :]
    ys = np.arange(FH)[:, None]
    stripe = ((xs + ys) // 3) % 2 == 0
    band = (ys < 4) | (ys >= FH - 4)
    yel = np.where(stripe, 1, 0)
    sel = band & (f[..., 3] > 0)
    f[sel & (yel == 1), :3] = (226, 190, 34)
    f[sel & (yel == 0), :3] = (26, 24, 20)
    for cx in (6, FW - 7):
        yy, xx = np.mgrid[0:FH, 0:FW]
        d = np.hypot(xx - cx, yy - FH / 2 + 0.5)
        ang = np.degrees(np.arctan2(yy - FH / 2 + 0.5, xx - cx)) % 360
        disc = d <= 6.5
        f[disc, :3] = (232, 196, 36)
        f[disc, 3] = 255
        blade = (d > 1.8) & (d <= 5.6) & (((ang + 90) % 120) < 60)
        f[blade | (d <= 1.2), :3] = (20, 18, 14)
        ring = (d > 6.5) & (d <= 7.5)
        f[ring & (yy >= 0), :3] = (14, 12, 10)
        f[ring, 3] = 255
    n = tile_noise(64, 6, 12, 3)
    g = np.array((110, 236, 60), float)[None, None, :] * (0.75 + 0.45 * n)[..., None]
    g[0] = g[0] * 1.25 + 20
    g[-1] *= 0.6
    bub = tile_noise(64, 6, 13, 2) > 0.78
    g[bub] = (210, 255, 150)
    e = np.array((40, 58, 34), float)[None, None, :] * (0.8 + 0.3 * noise(BW, 6, 14, 3))[..., None]
    sheet(outline(f), rgba(g), rgba(e), 'meltdown')


def abomination():
    f, c = base_frame((110, 34, 34), 21, 0.5)
    vein = np.abs(noise(FW, FH, 22, 5) - 0.5) < 0.04
    f[vein & (f[..., 3] > 0), :3] = (170, 60, 60)
    for cx, s in ((4, -1), (FW - 5, 1)):
        for k, (dy, ln) in enumerate(((3, 6), (8, 9), (12, 5))):
            for i in range(ln):
                x = cx + s * i
                if 0 <= x < FW:
                    pass
        yy, xx = np.mgrid[0:FH, 0:FW]
        for dy, h in ((-4, 4), (0, 6), (4, 4)):
            cyy = FH / 2 + dy
            tip = (np.abs(yy - cyy) <= np.maximum(0, h - np.abs(xx - cx) * 0.9) / 3) & (np.abs(xx - cx) <= 3)
            f[tip, :3] = (226, 214, 186)
            f[tip, 3] = 255
    n = tile_noise(64, 6, 23, 4)
    g = np.array((196, 30, 30), float)[None, None, :] * (0.7 + 0.5 * n)[..., None]
    g[0] = g[0] * 1.2 + 25
    g[-1] *= 0.55
    e = np.array((54, 18, 20), float)[None, None, :] * (0.8 + 0.3 * noise(BW, 6, 24, 3))[..., None]
    sheet(outline(f, (20, 6, 6)), rgba(g), rgba(e), 'abomination')


def bulwark():
    f, c = base_frame((112, 116, 120), 31, 0.18)
    for x in range(10, FW - 4, 22):
        f[1:FH - 1, x, :3] = (62, 64, 68)
    for x in range(5, FW - 2, 22):
        for y in (2, FH - 3):
            f[y, x, :3] = (196, 198, 200)
            f[y, x + 1, :3] = (70, 72, 74)
    rust = noise(FW, FH, 32, 4) > 0.75
    f[rust & (f[..., 3] > 0), :3] = (128, 84, 52)
    f[BY - 1:BY + BH + 1, BX - 1:BX + BW + 1, :3] = (14, 12, 12)
    n = tile_noise(64, 6, 33, 6)
    g = np.array((226, 132, 34), float)[None, None, :] * (0.8 + 0.3 * n)[..., None]
    xs = np.arange(64)
    g[:, xs % 16 == 0] *= 0.6
    g[0] = g[0] * 1.2 + 20
    g[-1] *= 0.6
    e = np.array((44, 40, 36), float)[None, None, :] * (0.85 + 0.2 * noise(BW, 6, 34, 3))[..., None]
    sheet(outline(f), rgba(g), rgba(e), 'bulwark')


def drifter():
    f, c = base_frame((64, 44, 82), 41, 0.4)
    rng = np.random.default_rng(42)
    for x in range(FW):
        cut = rng.integers(0, 3)
        if cut and f[0, x, 3]:
            f[:cut + 1, x, 3] = 0
        cut = rng.integers(0, 3)
        if cut:
            f[FH - cut - 1:, x, 3] = 0
    thread = (np.arange(FW) % 7 == 0)
    f[2:FH - 2, thread, :3] = (96, 70, 118)
    f[BY - 1:BY + BH + 1, BX - 1:BX + BW + 1, :3] = (14, 12, 16)
    f[BY - 1:BY + BH + 1, BX - 1:BX + BW + 1, 3] = 255
    n = tile_noise(64, 6, 43, 5)
    g = np.array((160, 96, 226), float)[None, None, :] * (0.7 + 0.5 * n)[..., None]
    g[0] = g[0] * 1.2 + 25
    g[-1] *= 0.55
    e = np.array((36, 26, 46), float)[None, None, :] * (0.8 + 0.3 * noise(BW, 6, 44, 3))[..., None]
    sheet(outline(f, (16, 10, 22)), rgba(g), rgba(e), 'drifter')


def runaway():
    f, c = base_frame((120, 118, 112), 51, 0.3)
    rng = np.random.default_rng(52)
    for _ in range(9):
        x0 = int(rng.integers(2, FW - 12))
        y0 = int(rng.integers(0, 3))
        for k in range(3):
            for i in range(10):
                xx, yy = x0 + i + k * 2, y0 + i // 2
                if 0 <= xx < FW and 0 <= yy < FH and f[yy, xx, 3] > 0 and not (BY - 1 <= yy <= BY + BH and BX - 1 <= xx <= BX + BW):
                    f[yy, xx, :3] = (46, 42, 38)
    for x in range(0, FW, 6):
        f[FH - 4:FH - 1, x:x + 3, :3] = np.where(f[FH - 4:FH - 1, x:x + 3, 3:4] > 0, (196, 120, 40), f[FH - 4:FH - 1, x:x + 3, :3])
    n = tile_noise(64, 6, 53, 4)
    g = np.array((232, 140, 40), float)[None, None, :] * (0.75 + 0.4 * n)[..., None]
    g[:, ::8] *= 0.7
    g[0] = g[0] * 1.2 + 20
    g[-1] *= 0.6
    e = np.array((46, 40, 34), float)[None, None, :] * (0.85 + 0.25 * noise(BW, 6, 54, 3))[..., None]
    sheet(outline(f), rgba(g), rgba(e), 'runaway')


def brood_mother():
    f, c = base_frame((150, 90, 110), 61, 0.45)
    yy, xx = np.mgrid[0:FH, 0:FW]
    for cx in range(8, FW - 4, 14):
        cy = 2 if (cx // 14) % 2 else FH - 3
        egg = ((xx - cx) ** 2 / 9 + (yy - cy) ** 2 / 4) < 1
        f[egg & (f[..., 3] > 0), :3] = (236, 170, 190)
        f[egg & (f[..., 3] > 0) & (((xx - cx) ** 2 + (yy - cy) ** 2) < 2), :3] = (255, 214, 120)
    f[BY - 1:BY + BH + 1, BX - 1:BX + BW + 1, :3] = (30, 10, 16)
    n = tile_noise(64, 6, 63, 5)
    g = np.array((214, 90, 140), float)[None, None, :] * (0.7 + 0.45 * n)[..., None]
    dots = tile_noise(64, 6, 64, 2) > 0.75
    g[dots] = (255, 200, 120)
    g[0] = g[0] * 1.2 + 20
    g[-1] *= 0.55
    e = np.array((50, 22, 34), float)[None, None, :] * (0.8 + 0.3 * noise(BW, 6, 65, 3))[..., None]
    sheet(outline(f, (30, 10, 18)), rgba(g), rgba(e), 'brood_mother')


def subject_zero():
    f, c = base_frame((214, 218, 222), 71, 0.12)
    for x in range(10, FW - 4, 20):
        f[2:FH - 2, x, :3] = (176, 182, 188)
    f[1:3, FW // 2 - 4:FW // 2 + 4, :3] = (200, 40, 40)
    f[0:4, FW // 2 - 1:FW // 2 + 1, :3] = (200, 40, 40)
    f[BY - 1:BY + BH + 1, BX - 1:BX + BW + 1, :3] = (16, 20, 28)
    g = np.zeros((6, 64, 3))
    g[:] = (20, 60, 110)
    ecg = [3, 3, 3, 3, 3, 2, 3, 3, 0, 5, 3, 3, 2, 2, 3, 3]
    for x in range(64):
        g[ecg[x % 16], x] = (140, 230, 255)
        g[:, x] *= 1.0
    g = g + np.array((0, 40, 80))[None, None, :] * (np.arange(6)[:, None, None] < 2)
    e = np.array((22, 28, 40), float)[None, None, :] * (0.85 + 0.2 * noise(BW, 6, 74, 3))[..., None]
    sheet(outline(f, (60, 64, 70)), rgba(g), rgba(e), 'subject_zero')


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    meltdown()
    abomination()
    bulwark()
    drifter()
    runaway()
    brood_mother()
    subject_zero()
    s = Image.new('RGBA', (220 * 3, 7 * 40), (60, 60, 64, 255))
    for i, n in enumerate(('meltdown', 'abomination', 'bulwark', 'drifter', 'runaway', 'brood_mother', 'subject_zero')):
        im = Image.open(os.path.join(OUT, n + '.png'))
        comp = Image.new('RGBA', (FW, FH), (0, 0, 0, 0))
        comp.paste(im.crop((0, 0, FW, FH)), (0, 0))
        comp.paste(im.crop((0, 24, BW, 30)), (BX, BY))
        comp.paste(im.crop((0, 16, 120, 22)), (BX, BY))
        comp = comp.resize((FW * 3, FH * 3), Image.NEAREST)
        s.paste(comp, (0, i * 40 + 2), comp)
    os.makedirs('build/preview', exist_ok=True)
    s.save('build/preview/bossbars.png')
