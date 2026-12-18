import math
import sys

import numpy as np

from common import Pose, clip_report, grid, lerp, shot, window

VIEWS = [(-35, 12), (0, 5), (90, 5), (180, 10), (-90, 5), (35, 12)]


def pose(limb_swing=0.0, amount=0.0, age=0.0, slam=-1.0, grab=-1.0, rip=-1.0, roar=-1.0, quake=-1.0):
    m = Pose('AbominationModel')
    amount = min(amount * 1.4, 1.0)
    step = limb_swing * 0.45
    swing = math.cos(step)
    breath = math.sin(age * 0.08)
    m.add('torso', xr=breath * 0.03)
    m.set('torso', zr=swing * 0.07 * amount)
    m.add('body', y=-abs(math.sin(step)) * 1.2 * amount)
    m.add('jaw', xr=(breath * 0.5 + 0.5) * 0.08)
    m.set('right_leg', xr=swing * 0.6 * amount)
    m.set('left_leg', xr=-swing * 0.6 * amount)
    m.add('right_arm', xr=-swing * 0.55 * amount)
    m.add('left_arm', xr=swing * 0.55 * amount)
    m.add('right_forearm', xr=-max(0.0, swing) * 0.3 * amount)
    m.add('left_forearm', xr=-max(0.0, -swing) * 0.3 * amount)
    g = m.get
    if slam >= 0:
        lift = window(slam, 0.0, 0.35)
        strike = window(slam, 0.38, 0.5)
        arm = lerp(strike, lerp(lift, g('right_arm', 'xr'), -2.7), 0.15)
        m.set('right_arm', xr=arm)
        m.set('left_arm', xr=arm)
        f = lerp(lift, g('right_forearm', 'xr'), -0.5) * (1 - strike)
        m.set('right_forearm', xr=f)
        m.set('left_forearm', xr=f)
        m.add('torso', xr=-0.25 * lift * (1 - strike) + 0.3 * strike)
        m.add('jaw', xr=0.5 * lift)
    if grab >= 0:
        reach = window(grab, 0.0, 0.25)
        rise = window(grab, 0.3, 0.7)
        hurl = window(grab, 1.75, 1.9)
        m.blend('right_arm', -1.7, 0.0, 0.15, reach)
        m.blend('right_arm', -2.6, -0.2, 0.15, rise)
        m.blend('right_arm', -0.4, 0.7, 0.1, hurl)
        m.blend_x('right_forearm', -0.7, rise * (1 - hurl))
        m.set('torso', yr=-0.35 * rise + 0.6 * hurl)
        m.add('torso', xr=-0.2 * rise)
        m.add('jaw', xr=0.45 * rise)
    if rip >= 0:
        bend = window(rip, 0.0, 0.5)
        lift = window(rip, 0.55, 1.0)
        hurl = window(rip, 1.42, 1.55)
        m.add('torso', xr=0.5 * bend * (1 - lift) - 0.25 * lift + 0.45 * hurl)
        arms = lerp(hurl, lerp(lift, lerp(bend, g('right_arm', 'xr'), 0.2), -2.9), -0.7)
        m.set('right_arm', xr=arms, zr=lerp(lift, g('right_arm', 'zr'), -0.25))
        m.set('left_arm', xr=arms, zr=lerp(lift, g('left_arm', 'zr'), 0.25))
        f = lerp(lift, g('right_forearm', 'xr'), -0.35)
        m.set('right_forearm', xr=f)
        m.set('left_forearm', xr=f)
    if roar >= 0:
        up = window(roar, 0.0, 0.35) * (1 - window(roar, 1.4, 1.7))
        m.add('torso', xr=-0.45 * up)
        m.add('head', xr=-0.5 * up)
        m.add('jaw', xr=0.75 * up)
        m.blend('right_arm', -0.7, 0.0, 0.95, up)
        m.blend('left_arm', -0.7, 0.0, -0.95, up)
    if quake >= 0:
        rise = window(quake, 0.0, 0.8)
        strike = window(quake, 0.95, 1.12)
        recover = window(quake, 1.5, 2.0)
        up = rise * (1 - strike)
        down = strike * (1 - recover)
        arms = lerp(down, lerp(up, g('right_arm', 'xr'), -3.0), -2.4)
        m.set('right_arm', xr=arms, zr=lerp(up, g('right_arm', 'zr'), -0.35))
        m.set('left_arm', xr=arms, zr=lerp(up, g('left_arm', 'zr'), 0.35))
        f = lerp(up, g('right_forearm', 'xr'), -0.6) * (1 - down)
        m.set('right_forearm', xr=f)
        m.set('left_forearm', xr=f)
        m.add('torso', xr=-0.35 * up + 0.75 * down)
        m.add('body', y=3.0 * down)
        m.add('head', xr=-0.3 * up)
        m.add('jaw', xr=0.7 * up + 0.3 * down)
    return m


SETS = {
    'idle': [dict()],
    'walk': [dict(limb_swing=s, amount=0.8) for s in (0.0, 3.5, 7.0, 10.5)],
    'slam': [dict(slam=t) for t in (0.2, 0.36, 0.5, 0.8)],
    'grab': [dict(grab=t) for t in (0.25, 0.7, 1.7, 1.9)],
    'rip': [dict(rip=t) for t in (0.5, 1.0, 1.4, 1.55)],
    'roar': [dict(roar=t) for t in (0.35, 1.0)],
    'quake': [dict(quake=t) for t in (0.8, 1.0, 1.12, 1.6)],
}

if __name__ == '__main__':
    if sys.argv[1] == 'clip':
        base = pose()
        R = ['right_forearm', 'right_hand']
        L = ['left_forearm', 'left_hand']
        mid = ['head', 'jaw', 'body', 'right_leg', 'left_leg', 'right_shin', 'left_shin']
        T = np.arange(0, 2.05, 0.05)
        cases = {'walk': [dict(limb_swing=s, amount=a) for s in np.arange(0, 14, 0.7) for a in (0.5, 1.0)]}
        for k in ('slam', 'grab', 'rip', 'roar', 'quake'):
            cases[k] = [{k: t, 'limb_swing': s, 'amount': a} for t in T for s, a in ((0, 0), (3.5, 0.8))]
        for label, kws in cases.items():
            worst = {}
            ground = -9
            for kw in kws:
                m = pose(**kw)
                for grp, others in ((R, mid + L + ['left_arm']), (L, mid + ['right_arm']), (['head', 'jaw'], ['torso'])):
                    hits, low = clip_report(m, grp, others, step=1.0)
                    if grp is not mid:
                        ground = max(ground, low) if grp[0] != 'head' else ground
                    for key, v in hits.items():
                        worst[key] = max(worst.get(key, 0), v)
            print(label, {'%s>%s' % k: round(v, 2) for k, v in worst.items()}, 'ground', round(ground, 2))
    else:
        name, out = sys.argv[1], sys.argv[2]
        views = VIEWS if len(sys.argv) < 4 else [VIEWS[int(i)] for i in sys.argv[3].split(',')]
        scale = int(sys.argv[4]) if len(sys.argv) > 4 else 6
        grid([shot('AbominationModel', 'abomination', pose(**kw), views, scale) for kw in SETS[name]], out)
