import math

LOOP = 12.0
FPS = 30
FRAMES = int(LOOP * FPS)
REST = (15.95, 4.74)
EDGE = (15.22, 4.52)
HALF = (15.62, 4.66)
A = (7.3, 16.0)
B = (9.6, 13.4)


def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * x * (x * (6 * x - 15) + 10)


def track(t, keys):
    t = t % LOOP
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ease((t - t0) / (t1 - t0))
    return keys[-1][1]


def mix(a, b, w):
    return a + (b - a) * w


GO = [(0, 0), (1.6, 0), (3.5, 1), (7.9, 1), (9.8, 0), (12, 0)]


def player(t):
    t = t % LOOP
    go = track(t, GO)
    sneak = track(t, [(0, 0), (1.3, 0), (2.0, 1), (9.6, 1), (10.4, 0), (12, 0)])
    lean = track(t, [(0, 0), (3.3, 0), (4.4, 1), (6.9, 1), (7.5, 0), (12, 0)])
    look = track(t, [(0, 0), (3.5, 0), (4.6, 1), (5.6, 0.9), (6.5, 1.04), (7.1, 1), (7.6, 0), (12, 0)])
    glance = 0.5
    nod = 0.05
    x = mix(REST[0], EDGE[0], go)
    z = mix(REST[1], EDGE[1], min(1.0, go * 1.4))
    yaw = mix(180.0, 100.0, min(1.0, go * 1.15))
    moving = abs(track(t + 0.05, GO) - go) / 0.05
    stride = min(1.0, moving * 1.6)
    step = math.sin(t * 7.5) * 0.42 * stride
    sway = math.sin(t * 2 * math.pi / 3.0)
    bob = math.cos(t * 2 * math.pi / 3.0)
    head_yaw = -glance * (1 - min(1.0, go * 1.3 + lean)) - 1.12 * look * (0.35 + 0.65 * min(1.0, go * 2.5))
    head_pitch = nod * (1 - look) - 0.10 * look + 0.07 * sneak * (1 - look)
    body_x = 0.5 * sneak + 0.16 * lean
    arm = 0.4 * sneak
    right = (arm - step * 0.8 + bob * 0.03 + 0.12 * lean, 0.0, 0.08 + sway * 0.035)
    left = (arm + step * 0.8 - bob * 0.03 - 1.05 * lean, 0.25 * lean, -0.08 - sway * 0.035)
    legs = 4.0 * sneak
    shift = {'head': (0, 4.2 * sneak + 0.6 * lean, -1.6 * lean), 'body': (0, 3.2 * sneak, 0), 'right_arm': (0, 3.2 * sneak, 0), 'left_arm': (0, 3.2 * sneak, 0),
             'right_leg': (0, 0.2 * sneak, legs), 'left_leg': (0, 0.2 * sneak, legs)}
    return dict(pos=(x, 1.0, z), yaw=yaw, head=(head_pitch, head_yaw, 0.0), body=(body_x, 0, 0), right_arm=right, left_arm=left,
                right_leg=(step, 0, 0), left_leg=(-step, 0, 0), shift=shift)


HEAD = [(0, 0), (0.8, 0), (2.6, 36), (4.0, 36), (5.9, -32), (7.6, -32), (9.6, 0), (12, 0)]
PITCH = [(0, 0), (2.2, 4), (4.0, 4), (5.6, 0), (12, 0)]


def bulwark(t):
    t = t % LOOP
    return dict(pos=(A[0], 1.0, A[1]), yaw=168.0, head_yaw=track(t, HEAD), head_pitch=track(t, PITCH),
                limb_swing=0.0, amount=0.0, age=t * 2 * math.pi / (4.0 * 0.07))
