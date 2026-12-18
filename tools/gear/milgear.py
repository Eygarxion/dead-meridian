import numpy as np

import mats as M
from core import Box, fbm3


def olive(seed):
    return M.rust_over(M.painted((84, 92, 60), chip=0.1, seed=seed), 0.12, seed=seed + 1)


def gunmetal(seed):
    return M.steel((62, 64, 66), seed=seed, dark=True, wear=0.18)


def workbench():
    top = M.decal(M.steel((120, 124, 120), seed=3001, wear=0.2), lambda f, c: M.shade_where(c, (f.name == 'up') & (fbm3(f.pos, 1.6, 3002) > 0.62), 0.7))
    frame = olive(3003)

    def drawers(f, c):
        if f.name != 'north':
            return c
        x, y = f.pos[..., 0], f.pos[..., 1]
        c = M.shade_where(c, (np.abs(y - 8) < 0.25) | (np.abs(y - 4) < 0.25) | (np.abs(x - 8) < 0.25), 0.55)
        handles = ((np.abs(y - 10) < 0.35) | (np.abs(y - 6) < 0.35) | (np.abs(y - 2) < 0.35)) & ((np.abs(x - 4.5) < 1.4) | (np.abs(x - 11.5) < 1.4))
        c = M.paint_where(c, handles, (190, 190, 182))
        stencil = (np.abs(y - 11.2) < 0.0)
        return M.paint_where(c, stencil, (220, 200, 90))
    b = [Box((0, 12, 0), (16, 13.5, 16), top)]
    b.append(Box((1, 0, 1), (15, 12, 15), M.decal(frame, drawers)))
    b.append(Box((0.5, 0, 0.5), (15.5, 0.8, 15.5), gunmetal(3004)))
    vise = gunmetal(3005)
    b += [Box((11, 13.5, 0.5), (14.5, 15, 3), vise), Box((11.5, 15, 0.5), (14, 16.5, 1.4), vise), Box((11.5, 15, 2.1), (14, 16.5, 3), vise),
          Box((12.5, 14, -0.5), (13, 14.5, 0.5), M.steel((170, 170, 170), seed=3006))]
    roll = M.fabric((206, 170, 70), seed=3007, weave=0.12)
    b.append(Box((2, 13.5, 8.5), (8, 15.2, 13), roll))
    b.append(Box((1.5, 13.5, 2), (6.5, 14, 6), M.fabric((214, 180, 82), seed=3008, weave=0.2)))
    b.append(Box((8.5, 13.5, 10), (10.5, 16.5, 12), M.glass((70, 90, 60), seed=3009)))
    b.append(Box((8.8, 16.5, 10.3), (10.2, 17.2, 11.7), M.solid((40, 40, 40), 0.05, seed=3010)))
    plate = M.solid((70, 76, 64), 0.08, seed=3011)
    b.append(Box((10, 13.5, 5), (15, 14.3, 9), plate))
    b.append(Box((0, 13.5, 14.5), (16, 22, 15.5), M.decal(M.painted((56, 60, 50), chip=0.08, seed=3012),
                                                           lambda f, c: M.shade_where(c, (f.name == 'north') & (np.floor(f.pos[..., 0]) % 2 == 0) & (np.floor(f.pos[..., 1]) % 2 == 0), 0.55))))
    tools = M.steel((150, 152, 150), seed=3013)
    b += [Box((2.5, 16, 14), (3.2, 20.5, 14.5), tools), Box((5, 17, 14), (7.5, 17.6, 14.5), tools), Box((5.9, 17.6, 14), (6.6, 20.5, 14.5), M.rubber((150, 30, 26), seed=3014))]
    return b


def sandbags(seed, r0, r1, h):
    bag = M.fabric((150, 136, 98), seed=seed, weave=0.1, wrinkle=0.3)
    b = []
    for row in range(int(h)):
        off = 0 if row % 2 == 0 else 2
        for x in range(-2 + off, 16, 4):
            if x + 4 > 0 and x < 16:
                b.append(Box((max(x, 0), row * 1.0, r0), (min(x + 4, 16) - 0.1, row * 1.0 + 0.95, r1), bag))
    return b


def hmg_base():
    leg = gunmetal(3101)
    b = []
    b.append(Box((2, 0, 3), (4, 1.2, 9), leg, rot=('y', 45, (3, 0.6, 6))))
    b.append(Box((12, 0, 3), (14, 1.2, 9), leg, rot=('y', -45, (13, 0.6, 6))))
    b.append(Box((7, 0, 6), (9, 1.2, 12), leg))
    b.append(Box((7, 1.2, 3.5), (9, 4, 5.5), leg))
    b.append(Box((6.5, 0, 2.5), (9.5, 12.5, 5.5), olive(3102)))
    b.append(Box((6, 12.5, 2), (10, 13.5, 6), leg))
    seat = M.fabric((48, 50, 44), seed=3103, wrinkle=0.2)
    b.append(Box((5, 7, 10), (11, 8.5, 15), seat))
    b.append(Box((7.3, 0, 11.5), (8.7, 7, 13), leg))
    b.append(Box((7.5, 4, 5.5), (8.5, 5, 11.5), leg))
    b += sandbags(3104, 0, 2.4, 6)
    return b


def hmg_gun():
    body = gunmetal(3201)
    dark = M.solid((26, 27, 28), 0.05, seed=3202)
    b = [Box((6, 17, -2), (10, 21, 9), body)]
    b.append(Box((6.5, 21, -1), (9.5, 22, 6), dark))
    b.append(Box((7, 18, -14), (9, 20, -2), M.decal(dark, lambda f, c: M.shade_where(c, (np.floor(f.pos[..., 2]) % 2 == 0) & (f.pos[..., 2] > -6), 0.6))))
    b.append(Box((6.5, 17.5, -16), (9.5, 20.5, -14), body))
    b.append(Box((7.5, 20, -15), (8.5, 21.5, -14.5), body))
    b.append(Box((10, 16, 1), (13.5, 20, 5), olive(3203)))
    belt = M.decal(M.solid((186, 146, 70), 0.08, seed=3204), lambda f, c: M.shade_where(c, np.floor(f.pos[..., 2] * 1.5) % 2 == 0, 0.7))
    b.append(Box((9.5, 18.5, 0), (10.5, 19.5, 6), belt))
    grip = M.rubber((30, 30, 30), seed=3205)
    b += [Box((5, 17.5, 9), (6, 19.5, 11), grip), Box((10, 17.5, 9), (11, 19.5, 11), grip), Box((6, 18, 9), (10, 19, 10), body)]
    b.append(Box((7.2, 13.5, 3.2), (8.8, 17, 4.8), M.steel((90, 92, 94), seed=3207, dark=True)))
    b.append(Box((6.6, 15.5, 2.6), (9.4, 16.2, 5.4), body))
    b.append(Box((5.2, 16, 2.5), (6, 19, 5.5), body))
    b.append(Box((10, 16, 2.5), (10.8, 19, 5.5), body))
    b.append(Box((3.5, 16, -4), (12.5, 23, -3.2), M.decal(olive(3206), lambda f, c: M.shade_where(c, (f.name == 'north') & (np.abs(f.pos[..., 0] - 8) < 1.3) & (np.abs(f.pos[..., 1] - 19) < 1.3), 0.2))))
    return b


def aa_base():
    plate = gunmetal(3301)
    b = [Box((0, 0, 0), (16, 2, 16), M.decal(olive(3302), lambda f, c: M.shade_where(c, (f.name == 'up') & (np.abs(np.hypot(f.pos[..., 0] - 8, f.pos[..., 2] - 8) - 6) < 0.3), 0.5)))]
    b.append(Box((3, 2, 3), (13, 4, 13), plate))
    b.append(Box((6, 4, 1), (10, 11, 5), olive(3303)))
    b.append(Box((7.5, 4, 5), (8.5, 5, 12), plate))
    for z in (0.5, 13.5):
        b.append(Box((1, 2, z), (15, 3, z + 2), plate))
    seat = M.fabric((46, 50, 40), seed=3304, wrinkle=0.2)
    b.append(Box((4.5, 8.5, 10), (11.5, 10, 15.5), seat))
    b.append(Box((5, 10, 14.5), (11, 16, 15.5), seat))
    b.append(Box((7, 2, 12), (9, 8.5, 14), plate))
    return b


def aa_gun():
    body = olive(3401)
    dark = gunmetal(3402)
    b = [Box((4, 13, -1), (12, 19, 7), body)]
    for x in (2.2, 12.2):
        b.append(Box((x, 14, -3), (x + 1.6, 17, 6), dark))
        b.append(Box((x + 0.3, 14.5, -16), (x + 1.3, 15.5, -3), dark))
        b.append(Box((x, 14, -16), (x + 1.6, 16, -14), dark))
        b.append(Box((x - 0.4, 17, 0), (x + 2, 21, 4), M.decal(body, lambda f, c: M.shade_where(c, np.floor(f.pos[..., 1] * 1.4) % 2 == 0, 0.75))))
    b.append(Box((3, 11, 1), (13, 13, 6), dark))
    b.append(Box((7, 10, 2), (9, 11, 4), dark))
    b.append(Box((6, 19, 1), (10, 23, 4), dark))
    ring = M.steel((180, 180, 176), seed=3403)
    b.append(Box((7.6, 23, 2.3), (8.4, 26, 2.7), ring))
    b.append(Box((6.2, 25.4, 2.3), (9.8, 26, 2.7), ring))
    grip = M.rubber((30, 30, 30), seed=3404)
    b += [Box((3, 13, 7), (4.5, 16, 10), grip), Box((11.5, 13, 7), (13, 16, 10), grip), Box((4, 14, 7), (12, 15, 8), dark)]
    b.append(Box((5, 12, 7), (11, 19, 7.8), M.decal(body, lambda f, c: M.paint_where(c, (f.name == 'south') & (np.abs(f.pos[..., 1] - 17.5) < 0.4) & (np.abs(f.pos[..., 0] - 8) < 2), (220, 200, 90)))))
    return b


def shifted(boxes, dy=0.0, dz=0.0, scale=1.0):
    out = []
    for b in boxes:
        lo = [b.lo[0], b.lo[1] + dy, b.lo[2] + dz]
        hi = [b.hi[0], b.hi[1] + dy, b.hi[2] + dz]
        rot = None
        if b.rot:
            a, ang, o = b.rot
            rot = (a, ang, (o[0], o[1] + dy, o[2] + dz))
        out.append(Box(lo, hi, b.mat, rot=rot))
    return out


MODELS = {
    'military_workbench': (workbench, 'solid', 2),
    'hmg_turret': (hmg_base, 'solid', 2),
    'hmg_turret_gun': (hmg_gun, 'solid', 2),
    'hmg_turret_full': (lambda: hmg_base() + hmg_gun(), 'solid', 2),
    'aa_gun': (aa_base, 'solid', 2),
    'aa_gun_gun': (aa_gun, 'solid', 2),
    'aa_gun_full': (lambda: aa_base() + aa_gun(), 'solid', 2),
}
SIMPLE = ['military_workbench', 'hmg_turret', 'aa_gun']
PICKAXE = ['military_workbench', 'hmg_turret', 'aa_gun', 'container_red', 'container_blue', 'container_green', 'container_orange', 'container_gray', 'container_door', 'prefab_panel']
