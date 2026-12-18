import sys

from humesh import Mesh, Cube as C

SKIN_GROW = 0.0
CLOTH = 0.25


def build():
    m = Mesh(128, 64)
    m.part('head', None, cubes=[C('head', -4, -8, -4, 8, 8, 8)])
    m.part('hat', None)
    m.part('crown', 'head', cubes=[C('crown', -4, -8, -4, 8, 8, 8, 0.45)])
    m.part('bangs', 'head', (0, -8, -4.5), cubes=[C('bangs', -4.5, 0, -0.5, 9, 4, 0.5)])
    m.part('lock_r', 'head', (-4.25, -5, -2.25), (0, 0, 0.06), cubes=[C('lock', -1, 0, -1.25, 1.5, 9, 2.5)])
    m.part('lock_l', 'head', (4.25, -5, -2.25), (0, 0, -0.06), cubes=[C('lock_l', -0.5, 0, -1.25, 1.5, 9, 2.5, share='lock', mirror=True)])
    m.part('hair_back', 'head', (0, -6.5, 3.5), (0.1, 0, 0), cubes=[C('hair_back', -4.5, 0, 0, 9, 11.5, 2)])
    m.part('ponytail', 'head', (0, -5, 4.5), (0.35, 0, 0), cubes=[C('pony_tie', -1, -0.5, -0.5, 2, 1.5, 1.5), C('pony', -1.5, 0.5, -0.5, 3, 4.5, 2.5)])
    m.part('pony_tip', 'ponytail', (0, 5, 0), (0.15, 0, 0), cubes=[C('pony_tip', -1, 0, -0.5, 2, 4, 2)])
    m.part('bun', 'head', (0, -8, 2), cubes=[C('bun', -2, -2.5, -1.5, 4, 3, 3.5)])
    m.part('puff', 'head', cubes=[C('puff', -5, -10, -3.5, 10, 5, 9.5)])

    m.part('body', None, cubes=[
        C('chest', -4, 0, -2, 8, 6, 4), C('chest_c', -4, 0, -2, 8, 6, 4, CLOTH),
        C('waist', -3.5, 6, -1.75, 7, 3, 3.5), C('waist_c', -3.5, 6, -1.75, 7, 3, 3.5, CLOTH),
        C('hips', -4, 9, -2, 8, 3, 4), C('hips_c', -4, 9, -2, 8, 3, 4, CLOTH)])
    m.part('bust', 'body', (0, 1.5, -1.5), (-0.42, 0, 0), cubes=[C('bust', -3.5, 0, -1.5, 7, 3.5, 2), C('bust_c', -3.5, 0, -1.5, 7, 3.5, 2, CLOTH)])
    m.part('collar', 'body', cubes=[C('collar', -4.5, -1, -2.5, 9, 1.5, 5)])
    m.part('lapel_r', 'body', (-2, 0.5, -2.5), (0, 0.22, 0), cubes=[C('lapel', -2.5, 0, -0.5, 2.5, 9, 0.5)])
    m.part('lapel_l', 'body', (2, 0.5, -2.5), (0, -0.22, 0), cubes=[C('lapel_l', 0, 0, -0.5, 2.5, 9, 0.5, share='lapel', mirror=True)])
    m.part('hood', 'body', (0, 0, 2), cubes=[C('hood', -3.5, -1.5, 0, 7, 4, 2.5)])
    m.part('backpack', 'body', (0, 1, 2.25), cubes=[C('pack', -3.5, 0, 0, 7, 8, 3), C('pack_pocket', -2.5, 4, 3, 5, 3, 1)])
    m.part('belt', 'body', cubes=[C('belt', -4.5, 8.5, -2.5, 9, 1.5, 5)])
    m.part('skirt', 'body', (0, 9, 0), cubes=[C('skirt', -4.5, 0, -2.5, 9, 5.5, 5)])

    for side, sx in (('right', -1), ('left', 1)):
        mir = side == 'left'
        share = (lambda k: k) if not mir else (lambda k: k)
        ux = -2 if not mir else -1
        hx = -1.75 if not mir else -0.75
        kx = -2.25 if not mir else -1.25
        m.part(side + '_arm', None, (5 * sx, 2, 0), cubes=[
            C(side + '_upper', ux, -2, -1.5, 3, 6, 3, share=None if not mir else 'right_upper', mirror=mir),
            C(side + '_upper_c', ux, -2, -1.5, 3, 6, 3, CLOTH, share=None if not mir else 'right_upper_c', mirror=mir)])
        m.part(side + '_forearm', side + '_arm', (0, 4, 1.5), cubes=[
            C(side + '_fore', ux, 0, -3, 3, 4.5, 3, share=None if not mir else 'right_fore', mirror=mir),
            C(side + '_fore_c', ux, 0, -3, 3, 4.5, 3, CLOTH, share=None if not mir else 'right_fore_c', mirror=mir),
            C(side + '_hand', hx, 4.5, -2.75, 2.5, 2, 2.5, share=None if not mir else 'right_hand', mirror=mir)])
        m.part(side + '_cuff', side + '_forearm', cubes=[C(side + '_cuffband', kx, 3.5, -3.5, 3.5, 1, 4, share=None if not mir else 'right_cuffband', mirror=mir)])
        lx = -2
        m.part(side + '_leg', None, (1.9 * sx, 12, 0), cubes=[
            C(side + '_thigh', lx, 0, -2, 4, 6, 4, share=None if not mir else 'right_thigh', mirror=mir),
            C(side + '_thigh_c', lx, 0, -2, 4, 6, 4, CLOTH, share=None if not mir else 'right_thigh_c', mirror=mir)])
        m.part(side + '_shin', side + '_leg', (0, 6, -2), cubes=[
            C(side + '_calf', -1.75, 0, 0.25, 3.5, 4.5, 3.5, share=None if not mir else 'right_calf', mirror=mir),
            C(side + '_calf_c', -1.75, 0, 0.25, 3.5, 4.5, 3.5, CLOTH, share=None if not mir else 'right_calf_c', mirror=mir),
            C(side + '_shoe', -2, 4.5, -0.75, 4, 1.5, 4.75, share=None if not mir else 'right_shoe', mirror=mir)])
        m.part(side + '_boot', side + '_shin', cubes=[C(side + '_bootcuff', -2.25, 1.5, -0.25, 4.5, 1, 4.5, share=None if not mir else 'right_bootcuff', mirror=mir)])
    return m


OPTIONAL = ['crown', 'bangs', 'lock_r', 'lock_l', 'hair_back', 'ponytail', 'bun', 'puff', 'collar', 'lapel_r', 'lapel_l', 'hood', 'backpack',
            'belt', 'skirt', 'right_cuff', 'left_cuff', 'right_boot', 'left_boot']

if __name__ == '__main__':
    m = build()
    used = m.pack()
    print('atlas rows used', used)
    m.save(sys.argv[1], sys.argv[2])
    open(sys.argv[3], 'w').write(m.preview_java())
