import math
import sys

from common import Pose, grid, shot, window

VIEWS = [(-35, 12), (0, 5), (90, 5), (180, 10), (-90, 5), (35, 12)]


def pose(limb_swing=0.0, amount=0.0, age=0.0, guard=0.0, charge=-1.0, stun=-1.0, punch=-1.0, bash=-1.0, lift=-1.0, roar=-1.0):
    m = Pose('BulwarkModel')
    amount = min(amount * 1.3, 1.0)
    step = limb_swing * 0.42
    swing = math.cos(step)
    breath = math.sin(age * 0.07)
    m.add('torso', xr=breath * 0.025)
    m.set('torso', zr=swing * 0.05 * amount)
    m.add('body', y=-abs(math.sin(step)) * amount)
    m.add('jaw', xr=(breath * 0.5 + 0.5) * 0.06)
    m.set('right_leg', xr=swing * 0.55 * amount)
    m.set('left_leg', xr=-swing * 0.55 * amount)
    m.set('right_shin', xr=max(0.0, -swing) * 0.5 * amount)
    m.set('left_shin', xr=max(0.0, swing) * 0.5 * amount)
    m.add('right_arm', xr=-swing * 0.5 * amount)
    m.add('left_arm', xr=swing * 0.12 * amount)
    m.add('right_forearm', xr=-max(0.0, swing) * 0.35 * amount)
    if guard > 0:
        m.set('right_leg', xr=m.get('right_leg', 'xr') * (1 - 0.4 * guard))
        m.set('left_leg', xr=m.get('left_leg', 'xr') * (1 - 0.4 * guard))
        m.add('body', y=1.5 * guard)
        m.add('torso', yr=0.28 * guard, xr=0.08 * guard)
        m.add('right_leg', xr=-0.25 * guard)
        m.add('right_shin', xr=0.3 * guard)
        m.add('left_leg', xr=-0.12 * guard)
        m.add('left_shin', xr=0.3 * guard)
        m.blend('left_arm', -1.4, 0.0, -0.1, min(1.0, guard * 1.6))
        m.add('left_arm', z=-2.0 * guard)
        m.blend('left_forearm', -0.1999, 0.307, 1.2593, guard * guard)
    if charge >= 0:
        lean = window(charge, 0.0, 0.6)
        stomp = math.sin(min(charge, 0.8) * math.pi * 2.5) * (1 - lean)
        m.add('torso', xr=0.45 * lean)
        m.add('head', xr=-0.35 * lean)
        m.add('body', y=1.5 * lean)
        m.blend_x('right_arm', -0.6, lean)
        m.add('left_arm', xr=-0.45 * lean)
        m.add('jaw', xr=0.6 * (1 - lean) + 0.2 * lean)
        m.add('right_leg', xr=stomp * 0.3)
    if stun >= 0:
        dazed = window(stun, 0.0, 0.2) * (1 - window(stun, 2.2, 2.5))
        wobble = math.sin(age * 0.35)
        m.add('torso', zr=wobble * 0.18 * dazed, xr=0.3 * dazed)
        m.add('head', zr=wobble * 0.3 * dazed, xr=0.35 * dazed)
        m.blend('left_arm', -0.85, 0.2, -0.35, dazed)
        m.blend('left_forearm', -1.5, 0.0, 0.0, dazed)
        m.blend_x('right_arm', 0.1, dazed)
        m.add('jaw', xr=0.4 * dazed)
        m.add('body', y=2.0 * dazed)
    if punch >= 0:
        wind = window(punch, 0.0, 0.3)
        hit = window(punch, 0.32, 0.45)
        back = window(punch, 0.6, 0.9)
        m.blend('right_arm', -1.0, 0.4, 0.5, wind * (1 - hit))
        m.blend('right_arm', -1.6, -0.3, 0.0, hit * (1 - back))
        m.blend_x('right_forearm', -0.9, wind * (1 - hit))
        m.add('torso', yr=0.4 * wind * (1 - hit) - 0.45 * hit * (1 - back))
    if bash >= 0:
        hit = window(bash, 0.32, 0.42)
        pull = window(bash, 0.0, 0.3) * (1 - hit)
        push = hit * (1 - window(bash, 0.6, 0.9))
        m.add('left_arm', xr=0.3 * pull - 0.3 * push, z=1.0 * pull - 3.0 * push)
        m.add('torso', yr=0.3 * pull - 0.35 * push, xr=0.2 * push)
    if lift >= 0:
        reach = window(lift, 0.0, 0.3)
        rise = window(lift, 0.35, 0.8)
        hurl = window(lift, 1.55, 1.7)
        m.add('torso', xr=0.35 * reach * (1 - rise) - 0.15 * rise * (1 - hurl) + 0.3 * hurl)
        m.blend('right_arm', -1.2, 0.0, 0.2, reach)
        m.blend('right_arm', -2.9, 0.0, 0.25, rise)
        m.blend('right_arm', -0.6, 0.2, 0.0, hurl)
        m.blend_x('right_forearm', -0.3, rise * (1 - hurl))
        m.add('jaw', xr=0.4 * rise)
    if roar >= 0:
        up = window(roar, 0.0, 0.35) * (1 - window(roar, 1.4, 1.7))
        m.add('torso', xr=-0.4 * up)
        m.add('head', xr=-0.55 * up)
        m.add('jaw', xr=0.8 * up)
        m.blend('right_arm', -0.5, 0.0, 1.0, up)
        m.blend('left_arm', -0.4, 0.2, -0.8, up)
        m.blend('left_forearm', -1.62, 0.0, 0.0, up)
    return m


SETS = {
    'idle': [dict()],
    'walk': [dict(limb_swing=s, amount=0.8) for s in (0.0, 3.74, 7.48, 11.2)],
    'guard': [dict(guard=g) for g in (0.33, 0.66, 1.0)] + [dict(guard=1.0, limb_swing=0.0, amount=0.6), dict(guard=1.0, limb_swing=7.48, amount=0.6)],
    'charge': [dict(guard=1.0, charge=t, limb_swing=t * 20, amount=a) for t, a in ((0.3, 0.0), (0.9, 0.0), (1.4, 1.0), (1.6, 1.0))],
    'stun': [dict(guard=g, stun=t, age=a) for g, t, a in ((0.6, 0.15, 3), (0.0, 1.0, 4.5), (0.0, 1.0, 13.5), (0.0, 2.4, 48))],
    'punch': [dict(punch=t) for t in (0.2, 0.3, 0.45, 0.7)],
    'bash': [dict(guard=1.0, bash=t) for t in (0.15, 0.3, 0.42, 0.75)],
    'lift': [dict(lift=t) for t in (0.3, 0.8, 1.5, 1.7)],
    'roar': [dict(roar=t) for t in (0.2, 0.8)] + [dict(roar=0.8, guard=1.0)],
}

if __name__ == '__main__':
    name, out = sys.argv[1], sys.argv[2]
    views = VIEWS if len(sys.argv) < 4 else [VIEWS[int(i)] for i in sys.argv[3].split(',')]
    scale = int(sys.argv[4]) if len(sys.argv) > 4 else 6
    grid([shot('BulwarkModel', 'bulwark', pose(**kw), views, scale) for kw in SETS[name]], out)
