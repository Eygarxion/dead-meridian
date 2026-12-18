import math
import sys

from common import Gait, Pose, grid, lerp, shot, window

VIEWS = [(-35, 12), (0, 5), (90, 5), (180, 10), (-90, 5), (35, 12)]


def squat(m, a):
    if a <= 0:
        return
    drop = 10.0 * (math.cos(0.45) - math.cos(0.45 + 0.6 * a)) + 10.0 * (math.cos(0.5) - math.cos(0.5 + 0.4 * a))
    for part in ('hips', 'right_leg', 'left_leg'):
        m.add(part, y=drop)
    for side in ('right', 'left'):
        m.add(side + '_leg', xr=-0.6 * a)
        m.add(side + '_shin', xr=1.0 * a)
        m.add(side + '_foot', xr=-0.4 * a)


def pose(limb_swing=0.0, amount=0.0, age=0.0, climb=0.0, crouch=0.0, leap=0.0, lift=0.0, landed=False, pin=0.0, screech=0.0, t=1.0, strike=-1.0, right=True):
    m = Pose('RunawayModel')
    g = Gait(limb_swing, amount, age, 0.6)
    amount = g.speed
    swing = math.sin(g.step)
    g.legs(m, 'right_leg', 'left_leg')
    rk = max(0.0, -swing) * 0.9 * amount
    lk = max(0.0, swing) * 0.9 * amount
    m.add('right_shin', xr=rk)
    m.add('left_shin', xr=lk)
    m.add('right_foot', xr=-rk * 0.6)
    m.add('left_foot', xr=-lk * 0.6)
    m.add('torso', xr=amount * 0.3)
    m.set('torso', zr=-swing * 0.1 * amount, yr=swing * 0.12 * amount)
    m.add('head', xr=-amount * 0.3)
    m.add('right_arm', xr=swing * 0.95 * amount)
    m.add('left_arm', xr=-swing * 0.95 * amount)
    m.add('right_forearm', xr=-max(0.0, swing) * 0.5 * amount)
    m.add('left_forearm', xr=-max(0.0, -swing) * 0.5 * amount)
    m.set('right_hand', xr=-0.1)
    m.set('left_hand', xr=-0.1)
    if climb > 0:
        c = math.sin(age * 0.55)
        m.blend_x('torso', -0.1, climb)
        m.blend_x('head', -0.45, climb)
        m.blend('right_arm', -2.5 + c * 0.55, 0.0, 0.25, climb)
        m.blend('left_arm', -2.5 - c * 0.55, 0.0, -0.25, climb)
        m.blend_x('right_forearm', -0.55 - c * 0.3, climb)
        m.blend_x('left_forearm', -0.55 + c * 0.3, climb)
        m.blend_x('right_leg', -1.0 - c * 0.5, climb)
        m.blend_x('left_leg', -1.0 + c * 0.5, climb)
        m.blend_x('right_shin', 1.6, climb)
        m.blend_x('left_shin', 1.6, climb)
    if crouch > 0:
        squat(m, crouch)
        m.blend_x('torso', 1.15, crouch)
        m.blend_x('head', -1.05, crouch)
        m.blend('right_arm', 0.55, 0.0, 0.6, crouch)
        m.blend('left_arm', 0.55, 0.0, -0.6, crouch)
        m.blend_x('right_forearm', -1.2, crouch)
        m.blend_x('left_forearm', -1.2, crouch)
    if leap > 0:
        if not landed:
            fall = max(0.0, min(1.0, 0.5 - lift * 2.0))
            m.blend_x('torso', lerp(fall, 1.05, 0.6), leap)
            m.blend_x('head', lerp(fall, -1.15, -0.7), leap)
            m.add('jaw', xr=0.7 * leap)
            m.blend('right_arm', lerp(fall, -2.5, -1.9), 0.0, lerp(fall, 0.3, 0.75), leap)
            m.blend('left_arm', lerp(fall, -2.5, -1.9), 0.0, -lerp(fall, 0.3, 0.75), leap)
            m.blend_x('right_forearm', lerp(fall, -0.15, -0.95), leap)
            m.blend_x('left_forearm', lerp(fall, -0.15, -0.95), leap)
            m.blend_x('right_leg', lerp(fall, 0.95, -1.0), leap)
            m.blend_x('left_leg', lerp(fall, 0.6, -0.8), leap)
            m.blend_x('right_shin', lerp(fall, 0.45, 1.3), leap)
            m.blend_x('left_shin', lerp(fall, 0.8, 1.1), leap)
            m.blend_x('right_foot', lerp(fall, 0.5, -0.3), leap)
            m.blend_x('left_foot', lerp(fall, 0.5, -0.3), leap)
        else:
            squat(m, leap * 0.75)
            m.blend_x('torso', 1.0, leap)
    if pin > 0:
        beat = math.sin(age * math.tau / 16)
        squat(m, pin * 0.8)
        m.blend_x('torso', 1.2, pin)
        m.blend_x('head', -0.85, pin)
        m.add('jaw', xr=0.6 * pin)
        m.blend('right_arm', -1.5 + beat, 0.0, -0.1, pin)
        m.blend('left_arm', -1.5 - beat, 0.0, 0.1, pin)
        m.blend_x('right_forearm', -0.6 - beat * 0.3, pin)
        m.blend_x('left_forearm', -0.6 + beat * 0.3, pin)
    if screech > 0:
        s = math.sin(min(1.0, t * 1.5) * math.pi / 2) * screech
        call = window(t, 0.25, 0.4) * (1 - window(t, 0.6, 0.85)) * screech
        m.blend_x('torso', -0.15, s)
        m.blend_x('head', -1.1, s)
        m.add('jaw', xr=1.1 * s)
        m.blend('right_arm', -0.6, 0.0, 1.5, s)
        m.blend('left_arm', -0.6, 0.0, -1.5, s)
        m.blend('right_arm', -2.6, 0.0, 0.5, call)
        m.blend_x('right_forearm', -0.9, s)
        m.blend_x('left_forearm', -0.9, s)
    if strike >= 0:
        side = 1.0 if right else -1.0
        arm, fore, hand, other = ('right_arm', 'right_forearm', 'right_hand', 'left_arm') if right else ('left_arm', 'left_forearm', 'left_hand', 'right_arm')
        rise = window(strike, 0.0, 0.15)
        slash = window(strike, 0.15, 0.38)
        settle = window(strike, 0.5, 1.0)
        up = rise * (1 - slash)
        through = slash * (1 - settle)
        m.blend(arm, -2.6, 0.0, side * 0.6, up)
        m.blend(arm, -0.7, 0.0, -side * 0.6, through)
        m.blend_x(fore, -1.0, up)
        m.blend_x(fore, -0.25, through)
        m.blend_x(hand, -0.5, up)
        m.blend_x(hand, 0.6, through)
        m.blend(other, 0.3, 0.0, -side * 0.4, through)
        m.add('torso', yr=side * (-0.35 * up + 0.55 * through), xr=0.2 * through)
        m.add('jaw', xr=0.5 * (up + through))
    return m


KEY = [dict(limb_swing=1.6, amount=1.0), dict(limb_swing=4.2, amount=1.0), dict(crouch=1.0), dict(leap=1.0, lift=0.5), dict(leap=1.0, lift=-0.5),
       dict(leap=1.0, landed=True), dict(pin=1.0, age=4), dict(screech=1.0, t=0.33), dict(screech=1.0, t=0.9), dict(strike=0.15), dict(strike=0.42, right=False),
       dict(climb=1.0, age=3)]

if __name__ == '__main__':
    rows, row = [], []
    for kw in KEY:
        row += shot('RunawayModel', 'runaway', pose(**kw), [(-90, 5), (-35, 12)], int(sys.argv[2]) if len(sys.argv) > 2 else 5)
        if len(row) >= 8:
            rows.append(row)
            row = []
    if row:
        rows.append(row)
    grid(rows, sys.argv[1])
