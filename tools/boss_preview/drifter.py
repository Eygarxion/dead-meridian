import math
import sys

from common import Gait, Pose, grid, lerp, shot, window

VIEWS = [(-35, 12), (0, 5), (90, 5), (180, 10), (-90, 5), (35, 12)]


def squat(m, amount, thigh, shin):
    if amount <= 0:
        return
    drop = 14.0 * (1 - math.cos(thigh * amount)) + 13.0 * (1 - math.cos((shin - thigh) * amount))
    for part in ('hips', 'right_leg', 'left_leg'):
        m.add(part, y=drop)
    m.blend_x('right_leg', -thigh, amount)
    m.blend_x('left_leg', -thigh, amount)
    m.blend_x('right_shin', shin, amount)
    m.blend_x('left_shin', shin, amount)


def pose(limb_swing=0.0, amount=0.0, age=0.0, dash=0.0, crouch=0.0, depth=1.0, leap=0.0, lift=0.0, landed=False, cling=0.0, scream=0.0,
         strike=-1.0, right=True):
    m = Pose('DrifterModel')
    g = Gait(limb_swing, amount, age, 0.55)
    amount = g.speed
    swing = math.sin(g.step)
    g.legs(m, 'right_leg', 'left_leg')
    m.set('right_shin', xr=max(0.0, -swing) * 1.1 * amount + 0.1)
    m.set('left_shin', xr=max(0.0, swing) * 1.1 * amount + 0.1)
    m.set('torso', zr=-swing * 0.12 * amount)
    m.add('torso', xr=amount * 0.25)
    m.set('skirt', xr=-amount * 0.25, zr=swing * 0.06 * amount)
    m.set('head', zr=0.2)
    m.set('fringe', xr=-m.get('head', 'xr') * 0.6 + amount * 0.2)
    m.set('mane', xr=0.1 + amount * 0.45)
    m.set('right_arm', xr=-swing * 0.6 * amount)
    m.set('left_arm', xr=swing * 0.6 * amount)
    m.add('right_forearm', xr=-(0.2 + max(0.0, swing) * 0.4 * amount))
    m.add('left_forearm', xr=-(0.2 + max(0.0, -swing) * 0.4 * amount))
    if dash > 0:
        run = math.sin(limb_swing * 0.9)
        m.blend_x('torso', 1.0, dash)
        m.blend_x('neck', -0.2, dash)
        m.blend_x('head', -0.9, dash)
        m.blend('right_arm', 1.2, 0.0, 0.5, dash)
        m.blend('left_arm', 1.2, 0.0, -0.5, dash)
        m.blend_x('right_forearm', 0.2, dash)
        m.blend_x('left_forearm', 0.2, dash)
        m.blend_x('mane', 1.3, dash)
        m.blend_x('fringe', 0.6, dash)
        m.blend_x('right_leg', run * 1.2, dash)
        m.blend_x('left_leg', -run * 1.2, dash)
        m.blend_x('right_shin', max(0.0, -run) * 1.6, dash)
        m.blend_x('left_shin', max(0.0, run) * 1.6, dash)
    if crouch > 0:
        squat(m, crouch * depth, 1.1, 2.0)
        m.blend_x('torso', 1.1, crouch)
        m.blend('right_arm', 0.7, 0.0, 0.8, crouch)
        m.blend('left_arm', 0.7, 0.0, -0.8, crouch)
        m.blend_x('right_forearm', -0.9, crouch)
        m.blend_x('left_forearm', -0.9, crouch)
        m.blend_x('head', -0.9, crouch)
        m.blend_x('mane', 0.5, crouch)
    if leap > 0:
        if not landed:
            fall = max(0.0, min(1.0, 0.5 - lift * 2.5))
            m.blend_x('torso', lerp(fall, 0.9, 0.25), leap)
            m.blend_x('head', lerp(fall, -0.9, -0.3), leap)
            m.blend('right_arm', lerp(fall, -2.7, -1.5), 0.0, lerp(fall, 0.25, 1.0), leap)
            m.blend('left_arm', lerp(fall, -2.7, -1.5), 0.0, -lerp(fall, 0.25, 1.0), leap)
            m.blend_x('right_forearm', lerp(fall, -0.2, -1.1), leap)
            m.blend_x('left_forearm', lerp(fall, -0.2, -1.1), leap)
            m.blend_x('right_leg', lerp(fall, 0.8, -1.0), leap)
            m.blend_x('left_leg', lerp(fall, 0.45, -0.7), leap)
            m.blend_x('right_shin', lerp(fall, 0.5, 1.3), leap)
            m.blend_x('left_shin', lerp(fall, 0.9, 1.0), leap)
            m.blend_x('mane', lerp(fall, 1.2, -0.4), leap)
            m.blend_x('fringe', lerp(fall, 0.7, -0.2), leap)
            m.blend_x('skirt', lerp(fall, 0.6, -0.5), leap)
        else:
            squat(m, leap * 0.6, 0.9, 1.6)
            m.blend_x('torso', 0.8, leap)
            m.blend('right_arm', 0.3, 0.0, 0.7, leap)
            m.blend('left_arm', 0.3, 0.0, -0.7, leap)
    if cling > 0:
        m.add('root', z=3.0 * cling)
        m.blend_x('torso', 0.75, cling)
        m.blend_x('neck', -0.2, cling)
        m.blend_x('head', -0.8, cling)
        m.add('jaw', xr=0.35 * cling)
        m.blend('right_arm', 0.9, 0.0, 1.9, cling)
        m.blend('left_arm', 0.9, 0.0, -1.9, cling)
        m.blend_x('right_forearm', -0.5, cling)
        m.blend_x('left_forearm', -0.5, cling)
        m.blend('right_leg', -1.25, 0.55, 0.0, cling)
        m.blend('left_leg', -1.05, -0.55, 0.0, cling)
        m.blend_x('right_shin', 2.4, cling)
        m.blend_x('left_shin', 2.2, cling)
        m.blend_x('mane', 0.15, cling)
        m.blend_x('fringe', 0.5, cling)
        m.blend_x('skirt', -0.6, cling)
    if scream > 0:
        s = scream
        m.blend_x('torso', -0.6, s)
        m.blend_x('neck', -0.3, s)
        m.blend_x('head', -1.1, s)
        m.add('jaw', xr=1.1 * s)
        m.blend('right_arm', -0.5, 0.0, 1.6, s)
        m.blend('left_arm', -0.5, 0.0, -1.6, s)
        m.blend_x('right_forearm', -0.8, s)
        m.blend_x('left_forearm', -0.8, s)
        m.blend_x('fringe', 0.9, s)
        m.blend_x('mane', 0.8, s)
        squat(m, 0.25 * s, 0.5, 0.9)
    if strike >= 0:
        side = 1.0 if right else -1.0
        arm, fore, other = ('right_arm', 'right_forearm', 'left_arm') if right else ('left_arm', 'left_forearm', 'right_arm')
        rise = window(strike, 0.0, 0.14)
        slash = window(strike, 0.14, 0.36)
        settle = window(strike, 0.5, 1.0)
        up = rise * (1 - slash)
        through = slash * (1 - settle)
        m.blend(arm, -2.5, 0.0, side * 0.5, up)
        m.blend(arm, -0.5, 0.0, -side * 0.55, through)
        m.blend_x(fore, -0.9, up)
        m.blend_x(fore, -0.3, through)
        m.blend(other, 0.6, 0.0, -side * 0.35, through)
        m.add('torso', yr=side * (-0.3 * up + 0.5 * through), xr=0.25 * through)
        m.add('head', xr=-0.2 * through)
        m.add('jaw', xr=0.5 * (up + through))
    return m


SETS = {
    'idle': [dict()],
    'key': [dict(crouch=1.0), dict(leap=1.0, lift=0.5), dict(leap=1.0, lift=-0.5), dict(leap=1.0, landed=True), dict(cling=1.0), dict(scream=1.0),
            dict(strike=0.14), dict(strike=0.4, right=False), dict(dash=1.0, limb_swing=1.7, amount=1.0)],
}

if __name__ == '__main__':
    name, out = sys.argv[1], sys.argv[2]
    views = VIEWS if len(sys.argv) < 4 else [VIEWS[int(i)] for i in sys.argv[3].split(',')]
    scale = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    grid([shot('DrifterModel', 'drifter', pose(**kw), views, scale) for kw in SETS[name]], out)
