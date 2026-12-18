import os
import sys

import numpy as np

from paint_bandit import Bandit, SIDES, camo, cells, fabric, leather, denim, plaid, plain, knit, rows, tone, open_front

CAMO = {
    'desert': [(196, 172, 124), (168, 140, 96), (140, 112, 76), (214, 196, 154)],
    'forest': [(84, 96, 60), (62, 74, 46), (104, 88, 62), (40, 46, 34)],
    'night': [(46, 50, 56), (34, 36, 40), (60, 64, 70), (26, 28, 30)],
}
SKINS = [(196, 146, 112), (150, 104, 74), (224, 182, 150), (112, 76, 54)]
HAIR = [(40, 30, 22), (24, 20, 18), (120, 90, 56), (30, 26, 24)]


def soldier(uv, camo_name, seed):
    b = Bandit(uv, 700 + seed, SKINS[seed % 4])
    b.hair(HAIR[seed % 4], front_rows=1, side_rows=2, back_rows=3, crop=True)
    b.face(iris=(60, 48, 36), brow=tone(HAIR[seed % 4], 0.9))
    b.stubble(tone(HAIR[seed % 4], 0.9), 0.35)
    uniform = camo(CAMO[camo_name])
    b.torso(uniform, fabric(tone(CAMO[camo_name][1], 0.85), 10, 0.15), lambda face, w, h: rows(2, 11)(face, w, h) if face != 'top' else np.zeros((h, w), bool))
    j = b.jacket
    pouch = tone(CAMO[camo_name][2], 0.8)
    for fx in (1, 3, 5):
        for fy in range(6, 9):
            j.dot('front', fx, fy, pouch)
            j.dot('front', fx + 1, fy, tone(pouch, 1.1))
        j.dot('front', fx, 6, tone(pouch, 0.75))
        j.dot('front', fx + 1, 6, tone(pouch, 0.75))
    j.dot('front', 6, 3, (190, 40, 30))
    j.dot('front', 1, 3, (60, 60, 64))
    b.sleeves(uniform, hands=plain((44, 42, 38), 5), hand_rows=2)
    for name in ('right_arm', 'left_arm'):
        b.cover[name].paint(plain(tone(CAMO[camo_name][1], 0.8), 6), sides=('west', 'east'), mask=cells([(fy, fx) for fy in range(1, 3) for fx in range(1, 3)]))
    b.trousers(uniform, boots=leather((48, 40, 32) if camo_name == 'desert' else (24, 22, 22)), boot_rows=4)
    b.laces((30, 30, 30))
    b.soles((14, 14, 14))
    b.belt((40, 40, 36), (110, 110, 110))
    return b


def commuter(uv):
    b = Bandit(uv, 801, SKINS[0])
    b.hair((58, 40, 26), front_rows=2, side_rows=3, back_rows=5)
    b.face(iris=(90, 70, 40))
    b.stubble((58, 40, 26), 0.3)
    shirt = plain((222, 220, 212), 6)
    b.torso(shirt, fabric((60, 66, 84), 10, 0.18), open_front((0, 12)))
    for fy in range(0, 7):
        b.body.dot('front', 3 if fy % 2 else 4, fy, (120, 30, 34))
    b.sleeves(fabric((60, 66, 84), 10, 0.18), hands=plain(b.skin, 6), hand_rows=1)
    b.trousers(fabric((48, 48, 54), 10, 0.2), boots=leather((40, 28, 20)), boot_rows=2)
    b.soles((20, 16, 14))
    b.belt((34, 26, 20), (180, 170, 140))
    return b


def mechanic(uv):
    b = Bandit(uv, 802, SKINS[1])
    b.hair((24, 20, 18), front_rows=1, side_rows=3, back_rows=4, crop=True)
    b.face(iris=(40, 30, 22), brow=(26, 20, 16))
    b.stubble((30, 24, 20), 0.7, full=True)
    over = fabric((54, 70, 98), 12, 0.35)
    b.torso(over)
    for fy in range(3, 6):
        b.body.dot('front', 2, fy, tone((54, 70, 98), 0.8))
    b.body.dot('front', 5, 2, (210, 210, 200))
    b.body.dot('front', 6, 2, (200, 60, 40))
    for fx, fy in ((2, 8), (5, 9), (3, 10)):
        b.body.blend('front', fx, fy, (30, 28, 24), 0.5)
    b.sleeves(over, length=6, hands=plain(b.skin, 8), hand_rows=6)
    for arm in b.arms():
        for fy in (9, 10, 11):
            arm.blend('front', 1, fy, (40, 36, 30), 0.4)
    b.trousers(over, boots=leather((60, 44, 30)), boot_rows=3)
    b.laces((30, 24, 18))
    b.soles((24, 20, 16))
    return b


def woodsman(uv):
    b = Bandit(uv, 803, SKINS[2])
    b.hair((120, 84, 50), front_rows=2, side_rows=4, back_rows=6)
    b.face(iris=(70, 100, 120), brow=(110, 76, 44))
    b.stubble((120, 84, 50), 0.85, full=True)
    flannel = plaid((90, 26, 24), (150, 40, 36), (40, 30, 30))
    b.torso(plain((60, 56, 52), 8), flannel, open_front((2, 12)))
    b.sleeves(flannel, hands=plain(b.skin, 6), hand_rows=1)
    b.trousers(denim((52, 70, 104)), boots=leather((96, 66, 40)), boot_rows=3)
    b.laces((50, 36, 22))
    b.soles((40, 30, 22))
    b.belt((70, 48, 30))
    b.hat.paint(knit((60, 74, 60)), mask=lambda face, w, h: np.ones((h, w), bool) if face == 'top' else (rows(0, 3)(face, w, h) if face != 'bottom' else np.zeros((h, w), bool)), soft=0.0)
    return b


def student(uv):
    b = Bandit(uv, 804, SKINS[3])
    b.hair((20, 18, 18), front_rows=2, side_rows=3, back_rows=5, crop=True)
    b.face(iris=(34, 26, 20), brow=(18, 16, 16))
    hoodie = fabric((120, 124, 130), 10, 0.2)
    b.torso(hoodie)
    for fx in range(2, 6):
        b.body.dot('front', fx, 8, tone((120, 124, 130), 0.85))
        b.body.dot('front', fx, 9, tone((120, 124, 130), 0.85))
    b.body.dot('front', 3, 1, (220, 220, 220))
    b.body.dot('front', 4, 2, (220, 220, 220))
    b.sleeves(hoodie, hands=plain(b.skin, 6), hand_rows=1)
    b.hood(fabric((112, 116, 122), 10, 0.2))
    b.trousers(denim((40, 44, 60)), boots=plain((230, 230, 226), 6), boot_rows=2)
    b.soles((200, 40, 40))
    return b


def professor(uv):
    b = Bandit(uv, 805, (214, 176, 148))
    b.hair((206, 204, 198), front_rows=1, side_rows=3, back_rows=5, crop=True)
    b.head.paint(plain(b.skin, 6), sides=('top',), mask=lambda face, w, h: np.pad(np.ones((3, 4), bool), ((0, h - 3), (2, w - 6))))
    b.face(iris=(70, 90, 110), brow=(220, 218, 212))
    b.stubble((214, 212, 206), 0.85, full=True)
    for fx in (1, 3, 4, 6):
        b.head.dot('front', fx, 4, (36, 36, 40))
    coat = plain((236, 236, 230), 5)
    b.torso(plain((90, 110, 140), 6), coat, open_front((2, 12)))
    for fy in range(0, 6):
        b.body.dot('front', 3 if fy % 2 else 4, fy, (120, 40, 40))
    b.jacket.dot('front', 6, 3, (60, 90, 160))
    b.jacket.dot('front', 6, 4, (220, 220, 220))
    b.sleeves(coat, hands=plain(b.skin, 6), hand_rows=1)
    b.trousers(fabric((70, 70, 76), 10, 0.15), boots=leather((40, 30, 24)), boot_rows=2)
    b.soles((24, 20, 16))
    return b

if __name__ == '__main__':
    uv, root = sys.argv[1], sys.argv[2]
    sold = os.path.join(root, 'soldier')
    surv = os.path.join(root, 'survivor')
    os.makedirs(sold, exist_ok=True)
    for i, name in enumerate(('desert', 'forest', 'night')):
        soldier(uv, name, i).write(os.path.join(sold, 'soldier_%s.png' % name))
    for i, make in enumerate((commuter, mechanic, woodsman, student)):
        make(uv).write(os.path.join(surv, 'male_%d.png' % i))
    professor(uv).write(os.path.join(surv, 'professor.png'))
    print('ok')
