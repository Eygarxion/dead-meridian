import math
import sys

from common import Gait, Pose, clip_report, grid, shot

VIEWS = [(-35, 12), (0, 5), (90, 5), (180, 10), (-90, 5), (35, 12)]


def pose(limb_swing=0.0, amount=0.0, age=0.0, lob=-1.0, vent=-1.0, attack=0.0):
    m = Pose('MeltdownModel')
    g = Gait(limb_swing, amount, age, 0.5)
    amount = g.speed
    swing = math.sin(g.step)
    g.legs(m, 'right_leg', 'left_leg')
    m.set('right_shin', xr=max(0.0, -swing) * 0.6 * amount)
    m.set('left_shin', xr=max(0.0, swing) * 0.6 * amount)
    m.add('hips', y=abs(math.cos(g.step)) * 1.2 * amount)
    m.set('hips', zr=swing * 0.07 * amount)
    m.set('torso', zr=-swing * 0.08 * amount)
    m.add('torso', xr=math.sin(age * 0.06) * 0.03)
    m.set('head', zr=math.sin(age * 0.05) * 0.08)
    m.set('right_arm', xr=-swing * 0.45 * amount)
    m.set('left_arm', xr=swing * 0.45 * amount)
    m.add('right_forearm', xr=-max(0.0, swing) * 0.3 * amount)
    if lob >= 0:
        t = lob
        smooth = lambda x: x * x * (3 - 2 * x)
        wind = smooth(t / 0.6) if t < 0.6 else 1 - smooth((t - 0.6) / 0.4)
        throwing = 0.0 if t < 0.6 else math.sin((t - 0.6) / 0.4 * math.pi)
        m.set('left_arm', xr=-2.6 * wind + throwing * 0.6 - 0.8 * throwing, zr=-0.12 + 0.2 * wind)
        m.set('left_forearm', xr=-0.25 - 0.55 * wind)
        m.set('torso', yr=-0.4 * wind + 0.5 * throwing)
        m.add('torso', xr=-(0.2 * wind - 0.4 * throwing))
    if vent >= 0:
        t = vent
        b = min(1.0, t * 2)
        build = b * b * (3 - 2 * b)
        burst = math.sin((t - 0.5) * 2 * math.pi) if t > 0.5 else 0.0
        m.add('torso', xr=-(0.3 * build - 0.5 * burst))
        m.add('head', xr=-0.35 * build)
        m.add('right_arm', zr=0.9 * build, xr=-0.4 * build)
        m.add('left_arm', zr=-0.9 * build, xr=-0.4 * build)
        m.add('hips', y=burst * 2.0)
    if attack > 0:
        strike = math.sin(attack * math.pi)
        m.set('right_arm', xr=-2.4 + strike * 2.4)
        m.set('right_forearm', xr=-0.3)
        m.add('torso', xr=strike * 0.3)
        m.set('torso', yr=0.25 * strike)
    return m


SETS = {
    'idle': [dict()],
    'walk': [dict(limb_swing=s, amount=0.8) for s in (0.0, 4.4, 8.8, 13.2)],
    'lob': [dict(lob=t) for t in (0.3, 0.6, 0.8, 0.95)],
    'vent': [dict(vent=t) for t in (0.3, 0.6, 0.75, 0.9)],
    'attack': [dict(attack=t) for t in (0.1, 0.5, 0.9)],
}

if __name__ == '__main__':
    if sys.argv[1] == 'clip':
        base = pose()
        left = ['sludge', 'left_forearm']
        others = [n for n in base.parts if n not in ('sludge', 'left_forearm', 'left_arm', 'root')]
        import numpy as np
        cases = {
            'walk': [dict(limb_swing=s, amount=a) for s in np.arange(0, 18, 1.0) for a in (0.5, 1.0)],
            'lob': [dict(lob=t) for t in np.arange(0, 1.01, 0.05)],
            'vent': [dict(vent=t) for t in np.arange(0, 1.01, 0.05)],
            'attack': [dict(attack=t, limb_swing=s, amount=0.8) for t in np.arange(0.05, 1.0, 0.1) for s in (0, 4.4, 8.8)],
        }
        for label, kws in cases.items():
            worst = {}
            ground = -9
            for kw in kws:
                m = pose(**kw)
                hits, low = clip_report(m, left, others, step=1.0)
                ground = max(ground, low)
                for k, v in hits.items():
                    worst[k] = max(worst.get(k, 0), v)
                hits, _ = clip_report(m, ['tank'], ['right_arm', 'left_arm', 'right_forearm', 'left_forearm', 'head'], step=1.0)
                for k, v in hits.items():
                    worst[k] = max(worst.get(k, 0), v)
            print(label, {'%s>%s' % k: round(v, 2) for k, v in worst.items()}, 'ground', round(ground, 2))
    else:
        name, out = sys.argv[1], sys.argv[2]
        views = VIEWS if len(sys.argv) < 4 else [VIEWS[int(i)] for i in sys.argv[3].split(',')]
        scale = int(sys.argv[4]) if len(sys.argv) > 4 else 6
        grid([shot('MeltdownModel', 'meltdown', pose(**kw), views, scale) for kw in SETS[name]], out)
