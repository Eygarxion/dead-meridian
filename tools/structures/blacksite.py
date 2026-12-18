import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'audit'))
import arch
import nuclear2 as N
from arch import Grid, Site
from kit import HORIZ, OPP, STEP, full
from lib import COLORS
from nuclear2 import BOSS, DOOR, GATE, MAIN, shell

ROOT = 'blacksite/'
NS = 'deadmeridian:'
M = 'deadmeridian:'
QUARTERS, MEDICAL, STORAGE, LABS = (NS + 'chests/nuclear_' + k for k in ('quarters', 'medical', 'storage', 'lab'))
RARE = NS + 'chests/nuclear_rare'
COLORS.update({
    M + 'lab_panel': (214, 228, 228), M + 'lab_panel_blue': (150, 176, 182), M + 'tech_panel': (116, 127, 131), M + 'tech_panel_dark': (38, 52, 61),
    M + 'tech_panel_vent': (46, 60, 68), M + 'tech_panel_lit': (96, 190, 200), M + 'lab_floor': (168, 174, 172), M + 'lab_floor_dark': (58, 72, 80),
    M + 'lab_floor_accent': (92, 66, 78), M + 'light_panel': (232, 248, 248), M + 'light_panel_dead': (66, 76, 80), M + 'board_concrete': (179, 183, 179),
    M + 'board_concrete_stained': (156, 160, 156), M + 'observation_glass': (150, 214, 222), M + 'observation_glass_cracked': (186, 226, 232),
    M + 'lab_console': (200, 214, 216), M + 'lab_console_broken': (150, 160, 160), M + 'research_computer': (70, 110, 120), M + 'research_table': (178, 186, 188),
    M + 'data_terminal': (90, 170, 180), M + 'info_screen': (40, 110, 124), M + 'info_screen_broken': (30, 40, 46), M + 'cold_wall_light': (206, 246, 250),
    M + 'service_panel': (116, 60, 73), M + 'sample_cabinet': (196, 214, 216), M + 'stasis_pod': (70, 190, 204), M + 'stasis_pod_empty': (120, 140, 146),
    M + 'stasis_pod_broken': (116, 80, 90), M + 'subject_platform': (176, 190, 192), M + 'specimen_case': (150, 170, 150), M + 'microscope': (60, 60, 64),
    M + 'specimen_jars': (150, 190, 150), M + 'suv_black': (34, 36, 40), M + 'suv_black_burnt': (60, 50, 44), M + 'concrete_panel': (150, 152, 144),
    M + 'concrete_panel_cracked': (140, 142, 134), M + 'concrete_panel_stained': (128, 130, 122), M + 'concrete_panel_mossy': (120, 136, 110),
})
PAL = {
    0: dict(back='stone', wall=M + 'board_concrete', ceil='smooth_stone', floor='smooth_stone', lane='smooth_stone', trim='gray_concrete', glass='glass_pane',
            door='waxed_weathered_copper_door', step=7, dead=0.3),
    1: dict(back='stone', wall=M + 'board_concrete', ceil='white_concrete', floor='light_gray_concrete', lane='smooth_stone', trim='gray_concrete',
            glass='glass_pane', door='birch_door', step=6, dead=0.2),
    2: dict(back='stone', wall=M + 'lab_panel', ceil='white_concrete', floor=M + 'lab_floor', lane=M + 'lab_floor_dark', trim=M + 'tech_panel',
            glass=M + 'observation_glass', door='waxed_oxidized_copper_door', step=5, dead=0.2),
    3: dict(back='deepslate', wall=M + 'tech_panel', ceil=M + 'tech_panel_dark', floor=M + 'lab_floor_dark', lane=M + 'lab_floor_accent', trim=M + 'tech_panel_dark',
            glass=M + 'observation_glass', door='waxed_oxidized_copper_door', step=4, dead=0.55),
    4: dict(back='deepslate', wall=M + 'tech_panel_dark', ceil=M + 'tech_panel_dark', floor=M + 'lab_floor_dark', lane=M + 'lab_floor_accent',
            trim=M + 'board_concrete', glass=M + 'observation_glass', door='waxed_oxidized_copper_door', step=6, dead=0.3),
}
PODS = ['stasis_pod', 'stasis_pod', 'stasis_pod_empty', 'stasis_pod_empty', 'stasis_pod_broken']


class Lab(N.Piece):
    def __init__(self, name, sx, sy, sz, level, seed, solid=True):
        Site.__init__(self, ROOT + name, sx, sy, sz, seed)
        self.name, self.level, self.pal = name, level, PAL[level]
        self.jigs = []
        self.loot = LABS
        if solid:
            self.fill(0, 0, 0, sx - 1, sy - 1, sz - 1, self.pal['back'])

    def wall_block(self, dy, h, rib):
        level = self.level
        if level <= 1:
            if dy == 1 or dy == h - 1:
                return 'smooth_stone'
            return M + ('board_concrete_stained' if rib or self.chance(0.06) else 'board_concrete')
        if level == 2:
            if rib or dy in (1, h - 1):
                return M + 'tech_panel'
            return M + ('lab_panel_blue' if dy == 3 else 'lab_panel')
        if level == 3:
            if rib:
                return M + ('tech_panel_lit' if dy == 3 else 'tech_panel_dark')
            return M + ('tech_panel_dark' if dy == 1 else 'tech_panel_vent' if dy == h - 2 else 'tech_panel')
        if rib:
            return M + 'board_concrete'
        return M + ('tech_panel_vent' if dy == 1 else 'tech_panel_lit' if dy == 3 else 'tech_panel_dark')

    def plan(self, y, h, x0, z0, g, floor=None, floors=None, door=None):
        pal = self.pal
        for r, row in enumerate(g.rows):
            for c, ch in enumerate(row):
                if ch in '#_':
                    continue
                for dy in range(1, h):
                    self.blocks.pop((x0 + c, y + dy, z0 + r), None)
                self.set(x0 + c, y + h, z0 + r, pal['ceil'])
        rooms = self.storey(y, h, x0, z0, g, wall=pal['wall'], floor=floor or pal['floor'], glass=pal['glass'], door=door or pal['door'],
                            rail='iron_bars', floors=floors)
        for r, row in enumerate(g.rows):
            for c, ch in enumerate(row):
                if ch == '#':
                    rib = (c + r) % pal['step'] == 0
                    for dy in range(1, h):
                        self.set(x0 + c, y + dy, z0 + r, self.wall_block(dy, h, rib))
        return rooms

    def panels(self, y, cells, step=4, dead=None, phase=None):
        dead = self.pal['dead'] if dead is None else dead
        phase = step // 2 if phase is None else phase
        for x, z in sorted(cells):
            if x % step == phase and z % step == phase and full(self.get(x, y, z)):
                self.set(x, y, z, M + ('light_panel_dead' if self.chance(dead) else 'light_panel'))

    def strip(self, y, cells):
        for x, z in cells:
            if full(self.get(x, y, z)):
                self.set(x, y, z, self.pal['lane'])

    def prop(self, name, x, y, z, facing='north', **props):
        if self.get(x, y, z) is not None or not full(self.get(x, y - 1, z)):
            return False
        self.mod(name, x, y, z, facing, **props)
        self.keep.add((x, y, z))
        self.no_furniture.add((x, z))
        return True

    def topped(self, room, x, z, facing, top):
        if self.add(room, 'lab_bench', x, z, facing) and top:
            self.item(room, top, x, z, facing, dy=2)

    def spill(self, room, count, items=('scattered_papers', 'broken_glass', 'debris', 'scattered_papers', 'blood_pool')):
        self.litter(room, count, list(items))

    def age(self):
        rate = {2: 1.0, 3: 1.5, 4: 1.5}.get(self.level, 0.0)
        sx, sy, sz = self.size
        if not rate or sz < 3:
            return

        def free(x, y, z):
            return (x, y, z) not in self.blocks and (x, y, z) not in self.keep
        for x in range(1, sx - 1):
            for z in range(1, sz - 1):
                for y in range(1, sy - 1):
                    if not free(x, y, z):
                        continue
                    below, above = self.get(x, y - 1, z), self.get(x, y + 1, z)
                    if full(below) and self.n(x, z, 5, 31 + y) > 0.76 and self.chance(0.5 * rate):
                        self.set(x, y, z, 'moss_carpet')
                        continue
                    if not full(above) or above in (M + 'light_panel', M + 'light_panel_dead'):
                        continue
                    sides = [d for d, (dx, dz) in STEP.items() if full(self.get(x + dx, y, z + dz))]
                    if sides and self.n(x, z, 4, 77) > 0.7 and self.chance(0.3 * rate):
                        props = {d: 'true' if d == sides[0] else 'false' for d in ('north', 'east', 'south', 'west')}
                        for k in range(self.R.randint(1, 4)):
                            if not free(x, y - k, z) or k and not free(x, y - k - 1, z):
                                break
                            self.set(x, y - k, z, 'vine', up='true' if k == 0 else 'false', **props)
                    elif free(x, y - 1, z) and free(x, y - 2, z) and free(x, y - 3, z) and self.n(x, z, 6, 57) > 0.74 and self.chance(0.22 * rate):
                        if self.chance(0.35):
                            self.set(x, y, z, 'hanging_roots', waterlogged='false')
                            continue
                        length = self.R.randint(1, 2)
                        for k in range(length):
                            berries = 'true' if self.chance(0.6) else 'false'
                            if k == length - 1:
                                self.set(x, y - k, z, 'cave_vines', age=self.R.randint(0, 25), berries=berries)
                            else:
                                self.set(x, y - k, z, 'cave_vines_plant', berries=berries)

    def deliver(self, preview=False):
        self.validate(verbose=False)
        self.finish(verbose=False)
        report = self.check() if self.entry else {'rooms': len(self.rooms), 'bad': []}
        self.age()
        sx, sy, sz = self.size
        for x in range(sx):
            for y in range(sy):
                for z in range(sz):
                    if (x, y, z) not in self.blocks:
                        self.blocks[(x, y, z)] = ('air', {})
        self.seal()
        N.Struct.save(self, os.path.join(N.DATA, 'structure', self.path + '.nbt'))
        N.PIECES[self.name] = self
        bad = report.get('bad') or []
        print('%-26s %3dx%2dx%3d rooms %2d bad %d conn %s decor %s' % (self.name, sx, sy, sz, report.get('rooms', 0), len(bad), report.get('connections', '-'),
                                                                       report.get('decor', '-')), bad if bad else '')
        return report

    def lamps(self, y, h, cells, step=5, kind=None):
        if self.level <= 1:
            for x, z in sorted(cells):
                if x % step == step // 2 and z % step == step // 2 and self.get(x, y + h - 1, z) is None and full(self.get(x, y + h, z)):
                    self.lamp(x, y + h - 1, z, flicker=self.chance(0.25))
        else:
            self.panels(y + h, cells, step)

    def lights(self, room, step=5):
        self.lamps(room.y, room.h, room.cells, step)

    def put(self, room, name, x, z, facing='north', **props):
        tall = HEIGHTS.get(name, 1)
        if any(self.get(x, room.y + dy, z) is not None for dy in range(2, tall + 1)):
            return False
        if not self.add(room, name, x, z, facing, **props):
            return False
        self.keep |= {(x, room.y + dy, z) for dy in range(2, tall + 1)}
        return True

    def side(self, room, side):
        x0, z0, x1, z1 = self.bounds(room)
        if side == 'n':
            return [(x, z0, 'south') for x in range(x0, x1 + 1)]
        if side == 's':
            return [(x, z1, 'north') for x in range(x0, x1 + 1)]
        if side == 'w':
            return [(x0, z, 'east') for z in range(z0, z1 + 1)]
        return [(x1, z, 'west') for z in range(z0, z1 + 1)]

    def line(self, room, side, names, inset=1, gap=1, tops=None):
        cells = self.side(room, side)
        cells = cells[inset:len(cells) - inset][::gap]
        placed = 0
        for i, (x, z, f) in enumerate(cells):
            name = names[i % len(names)]
            if name and self.put(room, name, x, z, f):
                placed += 1
                top = tops[i % len(tops)] if tops else None
                if top:
                    self.item(room, top, x, z, f, dy=2)
        return placed

    def islands(self, room, name='research_table', run=3, step=(6, 5), margin=3, chair='office_chair', end=None):
        x0, z0, x1, z1 = self.bounds(room)
        for zc in range(z0 + margin, z1 - margin + 2, step[1]):
            for xs in range(x0 + margin, x1 - margin - run + 2, step[0]):
                for k in range(run):
                    if self.put(room, name, xs + k, zc, 'north') and chair and k != 1 and self.chance(0.8):
                        self.put(room, chair, xs + k, zc - 1, 'south')
                if end and self.chance(0.6):
                    self.put(room, self.R.choice(end), xs + run, zc, 'north')

    def rows(self, room, names, step=(3, 2), margin=2, facing=None):
        x0, z0, x1, z1 = self.bounds(room)
        placed = 0
        for x in range(x0 + margin, x1 - margin + 1, step[0]):
            for z in range(z0 + margin, z1 - margin + 1, step[1]):
                name = self.R.choice(names)
                f = facing or ('east' if (x - x0) % (2 * step[0]) < step[0] else 'west')
                if name and self.put(room, name, x, z, f):
                    placed += 1
        return placed

    def walls(self, room, names, rate=0.12, height=3, limit=6):
        return self.wall_items(room, room.y, list(names), rate=rate, height=height, limit=limit)

    def cache(self, room, loot=None):
        for x, z, f in self.ring(room, solid_back=True):
            if self.fits(room, [(x, z)]) and self.chance(0.25):
                self.chest(x, room.y + 1, z, f, loot or self.loot)
                return True
        return False


HEIGHTS = {'sample_cabinet': 2, 'stasis_pod': 3, 'stasis_pod_empty': 3, 'stasis_pod_broken': 3, 'patient_monitor': 2, 'privacy_screen': 2, 'privacy_screen_stained': 2}


def pods(seed=2301, preview=False, name='sample/pods'):
    W, D, H = 33, 27, 12
    live = not name.startswith('sample')
    p = Lab(name, W, H + 2, D, 3, seed)
    p.loot = MEDICAL
    room = p.plan(0, H, 0, 0, shell(W, D, 'q'))[0]
    p.gate(16, 0, 'north', GATE, None, jig=live)
    fins = [(side, z) for side in ('w', 'e') for z in ((4, 9, 14, 19) if side == 'w' else (4, 9, 14))]
    for side, z in fins:
        xs = (1, 2, 3) if side == 'w' else (W - 4, W - 3, W - 2)
        for x in xs:
            for dy in range(1, H):
                p.set(x, dy, z, M + ('board_concrete_stained' if dy in (1, H - 1) else 'board_concrete'))
            p.no_furniture.add((x, z))
        tip, f = (4, 'east') if side == 'w' else (W - 5, 'west')
        p.mount('cold_wall_light', tip, 4, z, f)
    cx0 = 16
    slots = [('w', z) for z in (2, 6, 7, 11, 12, 16, 17)] + [('e', z) for z in (2, 6, 7, 11, 12)]
    for k, (side, z) in enumerate(slots):
        x, f = (2, 'east') if side == 'w' else (W - 3, 'west')
        if (side, z) in (('e', 11), ('e', 12)):
            p.set(x, 0, z, M + 'lab_floor_accent')
            p.prop('broken_glass' if z == 11 else 'debris', x, 1, z)
            p.blood(x + (-1 if side == 'e' else 1), 1, z)
            continue
        p.set(x, 0, z, M + 'lab_floor_accent')
        name = p.R.choice(PODS)
        p.prop(name, x, 1, z, f)
        p.keep |= {(x, 2, z), (x, 3, z)}
        if name == 'stasis_pod_broken':
            p.prop('broken_glass', x + (1 if side == 'w' else -1), 1, z)
    for x in (9, 23):
        for z in range(2, 20):
            p.set(x, H - 1, z, M + ('tech_panel_lit' if z % 3 == 0 else 'tech_panel_dark'))
        for z in (4, 7, 15, 18):
            name = p.R.choice(PODS)
            p.set(x, 0, z, M + 'lab_floor_accent')
            if p.prop(name, x, 1, z, 'east' if x < cx0 else 'west'):
                p.keep |= {(x, 2, z), (x, 3, z)}
                for dy in range(4, H - 1):
                    p.set(x, dy, z, 'polished_deepslate_wall')
                if name == 'stasis_pod_broken':
                    p.prop('broken_glass', x + (1 if x < cx0 else -1), 1, z)
    p.blood(W - 5, 1, 12)
    p.blood(W - 7, 1, 13)
    p.blood(W - 9, 1, 15)
    cx, cz = 16, 11
    for x in range(cx - 3, cx + 4):
        for z in range(cz - 3, cz + 4):
            ring = max(abs(x - cx), abs(z - cz))
            p.set(x, 0, z, M + ('lab_floor' if ring <= 1 else 'lab_floor_accent' if ring == 3 else 'lab_floor_dark'))
            if ring == 3:
                p.set(x, H, z, M + ('light_panel' if (x + z) % 2 == 0 else 'tech_panel_dark'))
            if ring <= 1:
                p.no_furniture.add((x, z))
    p.mod('subject_platform', cx, 1, cz, 'north')
    p.keep.add((cx, 1, cz))
    for dy in (H - 1, H - 2, H - 3):
        p.set(cx, dy, cz, M + 'tech_panel_dark')
    p.set(cx, H - 4, cz, M + 'light_panel')
    for x, z, f, name in ((cx - 4, cz - 2, 'east', 'research_computer'), (cx + 4, cz + 2, 'west', 'research_computer'), (cx - 4, cz + 2, 'east', 'lab_console_broken'),
                          (cx + 4, cz - 2, 'west', 'lab_console')):
        p.add(room, name, x, z, f)
    deck, front = 5, 20
    for x in range(1, W - 1):
        for z in range(front, D - 1):
            p.set(x, deck, z, M + 'tech_panel')
            p.no_furniture.add((x, z)) if z == front else None
    for x in (6, 16, 26):
        for dy in range(1, deck):
            p.set(x, dy, front, M + 'board_concrete')
    for i in range(deck):
        for x in (W - 3, W - 2):
            z = front - deck + i
            for dy in range(0, i + 1):
                p.set(x, dy, z, M + 'tech_panel')
            p.stairs(x, i + 1, z, 'south', block='polished_deepslate_stairs')
            p.no_furniture.add((x, z))
    for x in (W - 3, W - 2):
        p.no_furniture.add((x, front - deck - 1))
    for x in range(1, W - 3):
        for dy in (1, 2, 3):
            p.set(x, deck + dy, front, M + ('observation_glass_cracked' if (x, dy) in ((9, 2), (10, 2), (10, 1), (22, 3)) else 'observation_glass'))
        p.set(x, deck + 4, front, M + 'tech_panel_dark')
    for x in (W - 3, W - 2):
        p.set(x, deck + 4, front, M + 'tech_panel_dark')
    y = deck + 1
    for x in range(4, 27, 2):
        if x in (10, 16):
            continue
        p.prop('lab_console_broken' if x in (8, 20, 24) else 'lab_console', x, y, front + 1, 'south')
        if x % 4 == 0:
            p.prop('office_chair', x, y, front + 2, 'north')
    for x in (5, 14, 23):
        p.mount('info_screen' if x != 14 else 'info_screen_broken', x, y + 2, D - 2, 'north')
    for x in (9, 19, 28):
        p.mount('cold_wall_light', x, y + 2, D - 2, 'north')
    p.mount('data_terminal', 1, y + 1, 23, 'east')
    p.prop('sample_cabinet', 2, y, D - 2, 'north')
    p.prop('sample_cabinet', 3, y, D - 2, 'north')
    p.keep |= {(2, y + 1, D - 2), (3, y + 1, D - 2)}
    p.prop('corpse_slumped_doctor', 12, y, D - 2, 'north')
    p.prop('scattered_papers', 13, y, D - 3)
    p.prop('scattered_papers', 21, y, front + 3)
    p.chest(W - 2, y, D - 2, 'west', RARE)
    p.panels(H, [(x, z) for x in range(1, W - 1) for z in range(front + 1, D - 1)], step=5, dead=0.4)
    p.panels(H, [(x, z) for x in range(5, W - 5) for z in range(1, front) if max(abs(x - cx), abs(z - cz)) > 4], step=6, dead=0.65)
    for x, z, name, f in ((2, 22, 'medical_crate', 'east'), (2, 24, 'supply_crate_blue', 'east'), (3, 24, 'supply_crate_blue', 'east'), (8, 25, 'store_shelf', 'north'),
                          (9, 25, 'store_shelf', 'north'), (12, 25, 'hazard_barrel', 'north'), (13, 24, 'hazard_barrel', 'north'), (18, 25, 'locker', 'north'),
                          (19, 25, 'locker', 'north'), (22, 23, 'body_bag', 'north'), (24, 23, 'body_bag', 'north'), (28, 25, 'medical_cart', 'north')):
        if name in arch.TALL:
            if p.get(x, 1, z) is None and p.get(x, 2, z) is None:
                p.tall(name, x, 1, z, f)
                p.keep |= {(x, 1, z), (x, 2, z)}
        else:
            p.prop(name, x, 1, z, f)
    p.mount('emergency_lamp', 16, 3, D - 2, 'north')
    p.spill(room, 16, ('broken_glass', 'debris', 'blood_pool', 'scattered_papers', 'debris'))
    report = p.deliver(preview=4 if preview else False)
    reach(p, 'control deck', deck + 1, (10, front + 2))
    return report


def reach(p, label, feet, cell):
    import player
    blocks = {k: v for k, v in p.blocks.items() if v[0] not in ('air', 'jigsaw')}
    seen, jumps = player.explore(blocks, p.entry)
    up = {(x, z) for x, z, h in seen if abs(h - feet) < 0.1}
    ground = sum(1 for x, z, h in seen if abs(h - 1) < 0.1)
    print('  %s: floor cells %d, upper cells %d, target reached %s' % (label, ground, len(up), cell in up))
    return up


def arena(seed=2401, preview=False, name='sample/arena'):
    W, D, H = 57, 67, 23
    live = not name.startswith('sample')
    p = Lab(name, W, H + 2, D, 4, seed)
    g = shell(W, D, 'h')
    for x in range(W):
        for z in range(D):
            if min(x, W - 1 - x) + min(z, D - 1 - z) < 14:
                g.rows[z][x] = '#'
    room = p.plan(0, H, 0, 0, g)[0]
    p.gate(0, 33, 'west', BOSS, None, jig=live)
    cells = room.cells
    walls = {(x, z) for x in range(W) for z in range(D) if g.rows[z][x] == '#'}
    edge = {}
    for x, z in cells:
        d = 9
        for r in range(1, 6):
            if any((x + dx, z + dz) in walls for dx in range(-r, r + 1) for dz in range(-r, r + 1) if max(abs(dx), abs(dz)) == r):
                d = r
                break
        edge[(x, z)] = d
    cx, cz = 28, 33
    for x, z in cells:
        r = ((x - cx) ** 2 + (z - cz) ** 2) ** 0.5
        if r < 3.5:
            b = 'lab_floor'
        elif 7.5 <= r < 9:
            b = 'lab_floor_accent'
        elif 15 <= r < 16.2:
            b = 'lab_floor'
        else:
            b = 'lab_floor_dark'
        p.set(x, 0, z, M + b)
    p.mod('subject_platform', cx, 1, cz, 'north')
    p.keep.add((cx, 1, cz))
    for k, radius in enumerate((5, 4, 3, 2)):
        y = H - 1 - k
        for x in range(cx - radius, cx + radius + 1):
            for z in range(cz - radius, cz + radius + 1):
                rim = max(abs(x - cx), abs(z - cz)) == radius
                p.set(x, y, z, M + ('tech_panel_lit' if rim and k % 2 == 0 else 'tech_panel_dark'))
    for x in range(cx - 1, cx + 2):
        for z in range(cz - 1, cz + 2):
            p.set(x, H - 5, z, M + ('light_panel' if (x, z) != (cx, cz) else 'tech_panel_dark'))
    p.set(cx, H - 6, cz, M + 'light_panel')
    pylons = [(14, 17), (42, 17), (14, 49), (42, 49)]
    for px, pz in pylons:
        for x in range(px - 1, px + 2):
            for z in range(pz - 1, pz + 2):
                for y in range(1, H):
                    p.set(x, y, z, M + ('tech_panel_lit' if y == 3 else 'board_concrete_stained' if y in (1, 2) else 'board_concrete'))
                p.no_furniture.add((x, z))
        for f in HORIZ:
            dx, dz = STEP[f]
            p.mount('cold_wall_light', px + 2 * dx, 6, pz + 2 * dz, f)
            p.mount('cold_wall_light', px + 2 * dx, 14, pz + 2 * dz, f)
    deck = 9
    well = {(x, z) for x in (1, 2, 3) for z in range(19, 32)}
    gallery = {c for c, d in edge.items() if d <= 4 and c not in well}
    for x, z in gallery:
        p.set(x, deck, z, M + 'tech_panel')
    for i in range(deck):
        for x in (1, 2):
            z = 29 - i
            for dy in range(0, i + 1):
                p.set(x, dy, z, M + 'tech_panel')
            p.stairs(x, i + 1, z, 'north', block='polished_deepslate_stairs')
            p.no_furniture.add((x, z))
    for z in range(19, 21):
        for x in (1, 2, 3):
            p.set(x, deck, z, M + 'tech_panel')
    for x, z in ((1, 32), (2, 32), (3, 32), (3, 20)):
        p.set(x, deck + 1, z, 'polished_deepslate_wall')
    missing = set()
    for (x, z), d in sorted(edge.items()):
        if d != 4:
            continue
        if (x, z) in well:
            continue
        gone = p.n(x, z, 5, 91) > 0.82
        for dy in (1, 2, 3):
            if gone:
                missing.add((x, z))
                continue
            p.set(x, deck + dy, z, M + ('observation_glass_cracked' if p.n(x, z, 3, 92) > 0.78 and dy == 2 else 'observation_glass'))
        p.set(x, deck + 4, z, M + 'tech_panel_dark')
        if (x + z) % 7 == 0:
            for dy in range(1, deck):
                p.set(x, dy, z, M + 'board_concrete')
            p.no_furniture.add((x, z))
    for x, z in sorted(missing):
        for dy in (1,):
            p.set(x, deck + dy, z, 'polished_deepslate_wall')
        for dx, dz in STEP.values():
            n = (x + dx, z + dz)
            if edge.get(n, 0) > 4 and p.get(n[0], 1, n[1]) is None and p.chance(0.5):
                p.prop('broken_glass', n[0], 1, n[1])
    y = deck + 1
    consoles = 0
    for (x, z), d in sorted(edge.items()):
        if d != 3 or (x, z) in well or (x, z) not in gallery:
            continue
        toward = None
        for f, (dx, dz) in STEP.items():
            if edge.get((x + dx, z + dz)) == 4 and edge.get((x - dx, z - dz)) == 2:
                toward = f
        if toward and (x * 3 + z) % 5 == 0 and p.get(x, y, z) is None:
            p.mod('lab_console_broken' if p.chance(0.4) else 'lab_console', x, y, z, OPP[toward])
            p.keep.add((x, y, z))
            consoles += 1
    lights = 0
    for (x, z), d in sorted(edge.items()):
        if d != 1 or (x, z) in well:
            continue
        for f, (dx, dz) in STEP.items():
            if (x - dx, z - dz) in walls and (x + z) % 6 == 0:
                if (x, z) in gallery:
                    p.mount('info_screen' if (x + z) % 12 == 0 else 'cold_wall_light', x, y + 2, z, f)
                p.mount('cold_wall_light', x, 5, z, f)
                lights += 1
    for (x, z), d in sorted(edge.items()):
        if d != 1 or (x, z) in well or (x + 2 * z) % 9 != 0 or abs(z - 33) < 5 and x < 6:
            continue
        for f, (dx, dz) in STEP.items():
            if (x - dx, z - dz) in walls and p.get(x, 1, z) is None and p.get(x, 3, z) is None:
                p.set(x, 0, z, M + 'lab_floor_accent')
                p.prop(p.R.choice(PODS), x, 1, z, f)
                p.keep |= {(x, 2, z), (x, 3, z)}
                break
    for x, z, f in ((52, 30, 'west'), (52, 31, 'west'), (52, 35, 'west'), (52, 36, 'west')):
        if p.get(x, 1, z) is None:
            p.tall('server_rack', x, 1, z, f)
            p.keep |= {(x, 1, z), (x, 2, z)}
    p.prop('research_computer', 52, 1, 33, 'west')
    p.chest(54, y, 33, 'west', RARE)
    p.prop('corpse_scientist', 53, y, 40, 'north')
    p.prop('scattered_papers', 53, y, 38)
    p.prop('corpse_slumped_doctor', 28, y, 1, 'south')
    for _ in range(40):
        x, z = p.R.choice(sorted(cells))
        if edge[(x, z)] > 4 and p.get(x, 1, z) is None and (x, z) not in p.no_furniture and ((x - cx) ** 2 + (z - cz) ** 2) > 16:
            p.mod(p.R.choice(['debris', 'broken_glass', 'blood_pool', 'scattered_papers', 'shell_casings', 'debris']), x, 1, z, p.R.choice(HORIZ))
    p.panels(H, [c for c in cells if max(abs(c[0] - cx), abs(c[1] - cz)) > 6], step=6, dead=0.25)
    report = p.deliver(preview=False)
    up = reach(p, 'arena gallery', deck + 1, (53, 33))
    print('  gallery cells %d reached %d, consoles %d, wall lights %d, missing glass %d' % (len(gallery), len(up & gallery), consoles, lights, len(missing)))
    return report


WIDTH, HEIGHT = N.WIDTH, N.HEIGHT
CORR = N.CORR
LEVELS = (1, 2)
FLOORPAL = {1: 2, 2: 3}
ROOMS = {k: [] for k in LEVELS}
HALLS = {k: [] for k in LEVELS}
LOOTS = {0: STORAGE, 2: LABS, 3: MEDICAL, 4: LABS}
WRECK = {2: (0.1, 0.4), 3: (0.3, 0.6)}
EXTRAS = {2: ['medical_cart', 'trash_bin', 'specimen_case', 'supply_crate_blue', 'scattered_papers', 'medical_crate', 'metal_bench'],
          3: ['body_bag', 'debris', 'medical_crate', 'hazard_barrel', 'broken_glass', 'blood_pool']}
SIGNS = {2: ['info_screen', 'data_terminal', 'service_panel', 'info_screen', 'security_camera'], 3: ['info_screen_broken', 'service_panel', 'data_terminal', 'emergency_lamp']}
ROCK = {2: ['stone', 'cobblestone', 'andesite', 'tuff', 'mossy_cobblestone', 'moss_block'], 3: ['deepslate', 'cobbled_deepslate', 'tuff', 'cobbled_deepslate', 'mossy_cobblestone', 'moss_block'],
        4: ['deepslate', 'cobbled_deepslate', 'tuff', 'moss_block']}


def pool(key):
    return NS + ROOT + key


def use(p, level):
    p.level, p.pal = level, PAL[level]


def lane(p, cells, mid, axis, main):
    for x, z in cells:
        k = x if axis == 'z' else z
        if abs(k - mid) <= (1 if main else 0):
            p.set(x, 0, z, p.pal['lane'])


def cave_in(p, y, h, cells, origin, size, keep=()):
    rock = ROCK[p.level]
    ox, oz = origin
    for x, z in sorted(cells):
        d = max(abs(x - ox), abs(z - oz))
        if d >= size or (x, z) in keep:
            continue
        top = min(h - 1, int(round((size - d) * (h - 1) / max(size - 1.5, 1) + p.R.uniform(-0.8, 0.4))))
        for dy in range(1, top + 1):
            p.set(x, y + dy, z, p.R.choice(rock))
        if 0 <= top < h - 1 and p.chance(0.5):
            p.set(x, y + top + 1, z, 'cobbled_deepslate_slab' if p.level > 2 else 'cobblestone_slab', type='bottom', waterlogged='false')
        if d < size - 1:
            p.set(x, y + h, z, p.R.choice(rock))
        p.no_furniture.add((x, z))


def corridor(level, name, main=False, variant=0, seed=1, collapse=False):
    kind = MAIN if main else CORR
    w, h, length = WIDTH[kind] + 2, HEIGHT[kind] + 1, 21
    p = Lab('b%d/%s' % (level, name), w, h + 1, length, FLOORPAL[level], seed)
    p.plan(0, h, 0, 0, shell(w, length))
    inner = [(x, z) for x in range(1, w - 1) for z in range(1, length - 1)]
    lane(p, [(x, z) for x in range(1, w - 1) for z in range(0, length)], w // 2, 'z', main)
    lv = 'b%d/' % level
    ends = pool(lv + ('main' if main else 'corridors'))
    p.gate(w // 2, 0, 'north', kind, ends, frame=False)
    p.gate(w // 2, length - 1, 'south', kind, ends, frame=False)
    if main:
        sides = {0: [('west', DOOR, 'rooms'), ('east', GATE, 'halls')], 1: [('west', GATE, 'halls'), ('east', CORR, 'corridors')],
                 2: [('west', CORR, 'corridors'), ('east', DOOR, 'rooms')], 3: [('west', DOOR, 'rooms'), ('east', DOOR, 'rooms')]}[variant]
    else:
        sides = {0: [('west', DOOR, 'rooms'), ('east', DOOR, 'rooms')], 1: [('west', DOOR, 'rooms'), ('east', GATE, 'halls')],
                 2: [('east', DOOR, 'rooms'), ('west', GATE, 'halls')], 3: [('west', DOOR, 'rooms'), ('east', DOOR, 'rooms')]}[variant]
    for side, k, target in sides:
        p.gate(0 if side == 'west' else w - 1, 10, side, k, pool(lv + target))
    for z in (4, 16):
        for x in range(0, w):
            p.set(x, h - 1, z, M + 'board_concrete')
        for x in (0, w - 1):
            for dy in range(1, h - 1):
                p.set(x, dy, z, M + ('board_concrete_stained' if dy == 1 else 'board_concrete'))
    dress(p, h, w, length, inner, variant, main)
    if collapse:
        side = p.R.choice(['west', 'east'])
        gap = {(x, z) for x in ((w - 3, w - 2) if side == 'west' else (1, 2)) for z in range(length)}
        cave_in(p, 0, h, inner, (1 if side == 'west' else w - 2, 4 if variant % 2 else 16), 5 if not main else 6, keep=gap)
        for x, z in sorted(gap):
            if 1 <= z <= length - 2 and abs(z - (4 if variant % 2 else 16)) < 4 and p.get(x, 1, z) is None and p.chance(0.5):
                p.mod('debris', x, 1, z, 'north')
    return p.deliver()


def dress(p, h, w, length, inner, variant, main):
    level, mid = p.level, w // 2
    p.panels(h, [(mid, z) for z in range(1, length - 1)], step=3, phase=1)
    for z in range(2, length - 2, 6):
        x, f = (1, 'east') if (z // 6) % 2 else (w - 2, 'west')
        if level == 2 or p.chance(0.6):
            p.mount('cold_wall_light', x, 4, z, f)
    for z in range(6, length - 3, 4):
        if p.chance(0.45):
            x, f = (1, 'east') if p.chance(0.5) else (w - 2, 'west')
            p.mount(p.R.choice(SIGNS[level]), x, 3, z, f)
    free = [(x, z) for x, z in inner if (x, z) not in p.no_furniture and x in (1, w - 2)]
    p.R.shuffle(free)
    for x, z in free[:{0: 2, 1: 3, 2: 3, 3: 2}.get(variant, 2) + (2 if main else 0)]:
        name = p.R.choice(EXTRAS[level])
        if p.get(x, 1, z) is None:
            p.mod(name, x, 1, z, 'east' if x == 1 else 'west')
            p.no_furniture.add((x, z))
    if level >= 3 or variant == 2:
        for _ in range(3):
            x, z = p.R.choice(inner)
            if p.get(x, 1, z) is None and (x, z) not in p.no_furniture:
                p.blood(x, 1, z)


def dead_end(level, name, main, seed):
    kind = MAIN if main else CORR
    w, h, length = WIDTH[kind] + 2, HEIGHT[kind] + 1, 11
    p = Lab('b%d/%s' % (level, name), w, h + 1, length, FLOORPAL[level], seed)
    p.plan(0, h, 0, 0, shell(w, length))
    inner = [(x, z) for x in range(1, w - 1) for z in range(1, length - 1)]
    lane(p, [(x, z) for x in range(1, w - 1) for z in range(0, length)], w // 2, 'z', main)
    p.gate(w // 2, 0, 'north', kind, None, frame=False)
    p.panels(h, [(w // 2, z) for z in range(1, 5)], step=3, phase=1, dead=0.7)
    for x in range(1, w - 1):
        for z in range(4, length - 1):
            top = min(h - 1, int(round((z - 3) * (h - 1) / 4.0 + p.R.uniform(-1.0, 0.3))))
            for dy in range(1, top + 1):
                p.set(x, dy, z, p.R.choice(ROCK[p.level]))
            if z >= 6:
                p.set(x, h, z, p.R.choice(ROCK[p.level]))
            p.no_furniture.add((x, z))
    for name_, x, z in (('debris', 2, 3), ('broken_glass', w - 3, 2), ('corpse_scientist' if p.level == 2 else 'corpse_rubble', w // 2, 3)):
        if p.get(x, 1, z) is None:
            p.mod(name_, x, 1, z, 'north')
    p.mount('emergency_lamp', 1, 3, 2, 'east')
    return p.deliver()


def node(level, name, exits, main=False, seed=1):
    kind = MAIN if main else CORR
    w, h = WIDTH[kind] + 2, HEIGHT[kind] + 1
    p = Lab('b%d/%s' % (level, name), w, h + 1, w, FLOORPAL[level], seed)
    p.plan(0, h, 0, 0, shell(w, w))
    c = w // 2
    lane(p, [(x, z) for x in range(1, w - 1) for z in range(0, w)], c, 'z', main)
    lane(p, [(x, z) for x in range(0, w) for z in range(1, w - 1)], c, 'x', main)
    lv = 'b%d/' % level
    spots = {'north': (c, 0), 'south': (c, w - 1), 'west': (0, c), 'east': (w - 1, c)}
    for facing, k in exits:
        p.gate(*spots[facing], facing, k, pool(lv + ('main' if k == MAIN else 'corridors')), frame=False)
    for x, z in ((c, c), (c - 1, c), (c + 1, c), (c, c - 1), (c, c + 1)):
        p.set(x, h, z, M + 'light_panel')
    p.mount('info_screen' if p.level < 3 else 'info_screen_broken', w - 2, 3, 1, 'south')
    return p.deliver()


def plug(level, name, kind):
    w, h = WIDTH[kind] + 2, HEIGHT[kind] + 1
    p = Lab('b%d/%s' % (level, name), w, h + 1, 1, FLOORPAL[level], 1)
    for x in range(w):
        for dy in range(1, h):
            p.set(x, dy, 0, p.wall_block(dy, h, False))
        p.set(x, 0, 0, p.pal['floor'])
    p.jigs.append((w // 2, 1, 0, 'north', kind, None, 0))
    p.seal()
    final = p.wall_block(1, h, False)
    p.nbt[(w // 2, 1, 0)]['final_state'] = final if ':' in final else 'minecraft:' + final
    N.Struct.save(p, os.path.join(N.DATA, 'structure', p.path + '.nbt'))
    N.PIECES[p.name] = p


def ruin(p, rooms, amount):
    for r in rooms:
        if len(r.cells) < 12:
            continue
        p.litter(r, int(3 + 6 * amount), ['debris', 'broken_glass', 'blood_pool', 'scattered_papers', 'debris'])
        for x, z in sorted(r.cells):
            if p.get(x, r.y + r.h, z) == M + 'light_panel' and p.chance(amount * 0.7):
                p.set(x, r.y + r.h, z, M + 'light_panel_dead')


def dais(p, r, hw, hd):
    x0, z0, x1, z1 = p.bounds(r)
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    cells = {(x, z) for x in range(cx - hw, cx + hw + 1) for z in range(cz - hd, cz + hd + 1)} & r.cells
    for x, z in cells:
        p.set(x, r.y + 1, z, M + 'lab_floor_accent' if max(abs(x - cx) - hw, abs(z - cz) - hd) == 0 else p.pal['floor'])
    rim = set()
    for x, z in cells:
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                n = (x + dx, z + dz)
                if n not in cells and n in r.cells:
                    rim.add(n)
    for x, z in rim:
        p.slab(x, r.y + 1, z, 'polished_deepslate_slab' if p.level > 2 else 'smooth_stone_slab')
        p.keep.add((x, r.y + 1, z))
        p.no_furniture.add((x, z))
    top = arch.Room('P', r.y + 1, r.h - 1, cells)
    top.doors = 1
    top.clear = {(cx, cz - hd), (cx, cz + hd)} & cells
    p.rooms.append(top)
    return top


def cave(p, r, size):
    x0, z0, x1, z1 = p.bounds(r)
    corner = (x1 if p.chance(0.5) else x0, z1)
    cave_in(p, r.y, r.h, r.cells, corner, size, keep=r.clear)


def plan_text(w, d, shape='rect', cage=None, split=None):
    g = shell(w, d, 'r')
    if shape == 'L':
        g.fill(w - w // 2, d - d // 2, w - 1, d - 1, '#')
    elif shape == 'T':
        q = w // 4 + 1
        g.fill(0, d - d // 2, q, d - 1, '#').fill(w - 1 - q, d - d // 2, w - 1, d - 1, '#')
    elif shape == 'oct':
        k = min(w, d) // 4
        for x in range(w):
            for z in range(d):
                if min(x, w - 1 - x) + min(z, d - 1 - z) < k:
                    g.rows[z][x] = '#'
    if cage:
        hw, hd = cage
        cx, cz = w // 2, d // 2
        g.fill(cx - hw, cz - hd, cx + hw, cz + hd, '+').fill(cx - hw + 1, cz - hd + 1, cx + hw - 1, cz + hd - 1, 'X').put('D', (cx, cz - hd))
    if split:
        mark, at, letter, door = split
        g.v(at, 1, d - 2, mark).fill(at + 1, 1, w - 2, d - 2, letter).put('D', (at, door))
    return g.text()


OBSERVE = '\n'.join(['#' * 17] + ['#' + 'u' * 15 + '#'] * 4 + ['#++++D+++++++++##'[:16] + '#'] + ['#' + 'y' * 15 + '#'] * 7 + ['#' * 17])


def f_observation(p, R, rooms):
    u, y = R['u'], R['y']
    p.line(u, 's', ['lab_console', 'lab_console', None, 'lab_console_broken', 'lab_console', None], inset=1)
    p.walls(u, ['info_screen', 'data_terminal'], rate=0.12, limit=2)
    x0, z0, x1, z1 = p.bounds(y)
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    if p.level >= 3:
        p.mod('subject_platform', cx, 1, cz, 'north')
        p.keep.add((cx, 1, cz))
        p.no_furniture |= {(cx + dx, cz + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)}
        for x, f in ((x0, 'east'), (x1, 'west')):
            p.put(y, p.R.choice(PODS), x, z1, f)
        p.set(cx, y.h, cz, M + 'light_panel')
    else:
        p.put(y, 'stretcher', cx, cz, 'south')
        p.put(y, 'privacy_screen', cx - 3, cz, 'north')
    p.put(y, 'patient_monitor', cx + 2, cz, 'west')
    p.put(y, 'iv_stand', cx - 2, cz + 1, 'north')
    p.put(y, 'medical_cart', x1, z0 + 1, 'west')
    p.walls(y, ['emergency_lamp', 'security_camera'], rate=0.08, height=4, limit=2)
    p.lights(u, step=4)
    p.lights(y, step=4)
    p.spill(y, 4, ('blood_pool', 'broken_glass', 'scattered_papers'))
    p.body(y, ['corpse_patient', 'corpse_scientist', 'body_bag'])


def pod_line(p, room, side, inset=2, gap=2):
    cells = p.side(room, side)
    for x, z, f in cells[inset:len(cells) - inset][::gap]:
        name = p.R.choice(PODS)
        if p.put(room, name, x, z, f):
            p.set(x, room.y, z, M + 'lab_floor_accent')


def chamber_text():
    g = shell(27, 23, 'h')
    g.fill(9, 7, 17, 15, '+').fill(10, 8, 16, 14, 'X').put('D', (13, 7))
    return g.text()


def f_chamber(p, R, rooms):
    h, x = R['h'], R['X']
    x0, z0, x1, z1 = p.bounds(x)
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    p.mod('subject_platform', cx, 1, cz, 'north')
    p.keep.add((cx, 1, cz))
    p.no_furniture |= {(cx + dx, cz + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)}
    p.put(x, 'patient_monitor', x0, z1, 'east')
    p.put(x, 'iv_stand', x1, z1, 'north')
    for cell in sorted(x.cells):
        p.set(cell[0], x.h, cell[1], M + ('light_panel' if max(abs(cell[0] - cx), abs(cell[1] - cz)) == 2 and (cell[0] + cell[1]) % 2 == 0 else 'tech_panel_dark'))
    pod_line(p, h, 'w', inset=3, gap=3)
    pod_line(p, h, 'e', inset=3, gap=3)
    p.line(h, 's', ['lab_console', 'lab_console', 'lab_console_broken', None], inset=4)
    hx0, hz0, hx1, hz1 = p.bounds(h)
    for px, pz, f in ((x0 - 3, z0 - 1, 'east'), (x1 + 3, z0 - 1, 'west'), (x0 - 3, z1 + 1, 'east'), (x1 + 3, z1 + 1, 'west')):
        p.put(h, 'research_computer', px, pz, f)
    p.walls(h, ['cold_wall_light', 'info_screen_broken', 'cold_wall_light'], rate=0.1, height=6, limit=8)
    p.lights(h, step=5)
    p.spill(h, 12, ('broken_glass', 'debris', 'blood_pool', 'scattered_papers'))
    p.spill(x, 3, ('blood_pool', 'broken_glass'))
    p.cache(h)


def apply(p, r, ops):
    x0, z0, x1, z1 = p.bounds(r)
    cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    for op in ops:
        kind, args = op[0], op[1:]
        kw = args[-1] if args and isinstance(args[-1], dict) else {}
        args = [a for a in args if not isinstance(a, dict)]
        if kind == 'line':
            p.line(r, args[0], args[1], **kw)
        elif kind == 'islands':
            p.islands(r, **kw)
        elif kind == 'rows':
            p.rows(r, args[0], **kw)
        elif kind == 'walls':
            p.walls(r, args[0], **kw)
        elif kind == 'pods':
            pod_line(p, r, args[0], **kw)
        elif kind == 'podgrid':
            for x in range(x0 + 3, x1 - 2, 3):
                for z in range(z0 + 3, z1 - 2, 3):
                    if p.chance(0.85) and p.put(r, p.R.choice(PODS), x, z, 'north'):
                        p.set(x, r.y, z, M + 'lab_floor_accent')
        elif kind == 'ring':
            n = args[0]
            for dx, dz, f in ((-n, 0, 'east'), (n, 0, 'west'), (0, -n, 'south'), (0, n, 'north'), (-n + 1, -n + 1, 'south'), (n - 1, n - 1, 'north'),
                              (-n + 1, n - 1, 'north'), (n - 1, -n + 1, 'south')):
                name = p.R.choice(args[1])
                if name and p.put(r, name, cx + dx, cz + dz, OPP[f] if kw.get('out') else f) and name in PODS:
                    p.set(cx + dx, r.y, cz + dz, M + 'lab_floor_accent')
        elif kind == 'center':
            for k, name in enumerate(args[0]):
                p.put(r, name, cx - (len(args[0]) // 2) * 2 + k * 2, cz, kw.get('facing', 'north'))
        elif kind == 'bank':
            length, count, tops = kw.get('len', 5), kw.get('count', 1), kw.get('tops')
            for b in range(count):
                zc = cz + (b * 2 - (count - 1)) * 2
                for k in range(length):
                    x = cx - length // 2 + k
                    for z, f in ((zc, 'north'), (zc + 1, 'south')):
                        name = p.R.choice(args[0])
                        if name and p.put(r, name, x, z, f):
                            if name in PODS:
                                p.set(x, r.y, z, M + 'lab_floor_accent')
                            if tops and p.chance(0.6):
                                top = p.R.choice(tops)
                                if top:
                                    p.item(r, top, x, z, f, dy=2)
        elif kind == 'pool':
            for dx in range(-args[0] * 2, args[0] * 2 + 1, 2):
                p.desk(r, cx + dx, cz, 'north')
                p.desk(r, cx + dx, cz + 1, 'south')
        elif kind == 'table':
            for dx in range(-args[0], args[0] + 1):
                if p.put(r, 'metal_table', cx + dx, cz) and p.chance(0.8):
                    p.put(r, 'office_chair', cx + dx, cz - 1, 'south')
                    p.put(r, 'office_chair', cx + dx, cz + 1, 'north')
        elif kind == 'platform':
            p.mod('subject_platform', cx, r.y + 1, cz, 'north')
            p.keep.add((cx, r.y + 1, cz))
            p.no_furniture |= {(cx + dx, cz + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)}
            p.set(cx, r.y + r.h, cz, M + 'light_panel')
        elif kind == 'stall':
            gate = r.gates[0] if r.gates else min(r.cells)
            x, z = max(sorted(r.cells), key=lambda c: abs(c[0] - gate[0]) + abs(c[1] - gate[1]))
            if not p.taken(r, x, z) and len(r.cells) > 1:
                p.item(r, 'toilet', x, z, 'south' if gate[1] > z else 'north' if gate[1] < z else 'east' if gate[0] > x else 'west')
        elif kind == 'chest':
            if p.fits(r, [(cx, cz)]):
                p.chest(cx, r.y + 1, cz, 'north', args[0])
        elif kind == 'run':
            p.wall_run(r, args[0], **kw)
        elif kind == 'spill':
            p.spill(r, args[0], *args[1:])
        elif kind == 'body':
            if p.chance(kw.get('rate', 0.7)):
                p.body(r, args[0])
        elif kind == 'cache':
            p.cache(r, *args)
        elif kind == 'lights':
            p.lights(r, *args)
        elif kind == 'blood':
            for _ in range(args[0]):
                x, z = p.R.choice(sorted(r.cells))
                if p.get(x, r.y + 1, z) is None and (x, z) not in p.no_furniture:
                    p.blood(x, r.y + 1, z)


def make(spec):
    def fill(p, R, rooms):
        for r in rooms:
            ops = spec.get(r.kind, spec.get('*'))
            if ops:
                apply(p, r, ops)
    return fill


def room(level, name, w, d, h, text, fill, kind=DOOR, door_x=None, seed=1, floors=None, loot=None, wreck=0.0, post=()):
    p = Lab('b%d/%s' % (level, name), w, h + 1, d, FLOORPAL[level], seed)
    p.loot = loot or LOOTS[p.level]
    rooms = p.plan(0, h, 0, 0, N.parse(text), floors=floors)
    p.gate(door_x if door_x is not None else w // 2, 0, 'north', kind, None)
    main = max((r for r in rooms if r.kind == 'r'), key=lambda r: len(r.cells), default=rooms[0])
    for feature in post:
        if feature[0] == 'dais':
            rooms.append(dais(p, main, feature[1], feature[2]))
        elif feature[0] == 'cave' and (wreck > 0.2 or feature[-1] == 'always'):
            cave(p, main, feature[1])
    fill(p, {r.kind: r for r in rooms}, rooms)
    if wreck:
        ruin(p, rooms, wreck)
    return p.deliver()


CONS = ['lab_console', 'lab_console', 'lab_console_broken', None]
SCREENS = ['info_screen', 'cold_wall_light', 'data_terminal', 'info_screen']
DIM = ['cold_wall_light', 'emergency_lamp', 'info_screen_broken', 'service_panel']
GLASSY = ('broken_glass', 'scattered_papers', 'blood_pool', 'debris')
PAPERS = ('scattered_papers', 'scattered_papers', 'broken_glass', 'backpack')
TANKS = ['specimen_tank', 'specimen_tank', 'specimen_tank_broken']
RESTROOM = '\n'.join(['#' * 13] + ['#' + 'w' * 11 + '#'] * 3 + ['#D#D#D#D#####'] + ['#t#t#t#t#####'] * 2 + ['#' * 13])
GALLERY = '\n'.join(['#' * 19] + ['#' + 'u' * 17 + '#'] * 3 + ['#++++++++D++++++++#'] + ['#' + 'G' * 17 + '#'] * 5 + ['#' * 19])
VIEWER = [('line', 's', CONS, {'inset': 1}), ('walls', ['info_screen', 'data_terminal'], {'rate': 0.12, 'limit': 2}), ('lights', 4), ('spill', 2)]
W4 = {'rate': 0.1, 'height': 4, 'limit': 5}


def E(name, w, d, h, text, ops, loot=None, floors=None, hall=False, post=(), door_x=None):
    return dict(name=name, w=w, d=d, h=h, text=text, fill=ops if callable(ops) else make(ops), loot=loot, floors=floors or {}, hall=hall, post=post, door_x=door_x)


CATALOG = {
    1: [
        E('admin_pool', 21, 15, 7, plan_text(21, 15, 'oct'), {'r': [('pool', 3), ('walls', SCREENS, W4), ('run', ['trash_bin', None, None, None, 'specimen_case', None, None], {'rate': 0.5, 'limit': 3}),
                                                                   ('lights', 4), ('spill', 5, PAPERS), ('body', ['corpse_bitten', 'corpse_scientist'], {'rate': 0.4})]}, QUARTERS),
        E('manager_office', 19, 13, 7, plan_text(19, 13, split=('+', 11, 'g', 6)), {'r': [('pool', 1), ('walls', SCREENS, W4), ('lights', 4), ('spill', 3, PAPERS)],
                                                                                    'g': [('table', 1), ('walls', ['info_screen'], {'rate': 0.2, 'limit': 1}), ('lights', 3), ('cache',)]}, QUARTERS,
          {'g': 'gray_wool'}, door_x=5),
        E('conference', 19, 13, 7, plan_text(19, 13, 'oct'), {'r': [('table', 4), ('walls', ['info_screen', 'info_screen', 'cold_wall_light'], {'rate': 0.16, 'height': 3, 'limit': 5}), ('lights', 4),
                                                                   ('spill', 4, PAPERS)]}, QUARTERS, {'r': 'cyan_terracotta'}),
        E('canteen', 23, 17, 7, plan_text(23, 17, 'L'), {'r': [('islands', {'name': 'metal_table', 'run': 2, 'step': (5, 4), 'margin': 3, 'chair': 'metal_bench'}),
                                                              ('run', ['vending_machine', None, None, 'trash_bin', None, None, 'kitchen_counter', 'kitchen_sink', None, None], {'rate': 0.7, 'limit': 7}),
                                                              ('lights', 4), ('spill', 5, PAPERS), ('body', ['corpse_bitten', 'corpse_legless'], {'rate': 0.5})]}, QUARTERS,
          {'r': 'white_concrete'}, door_x=5),
        E('lounge', 17, 15, 7, plan_text(17, 15, 'oct'), {'r': [('ring', 3, ['sofa', 'armchair', 'sofa']), ('center', ['metal_table']), ('run', ['vending_machine', None, None, None, 'trash_bin', None, None, None],
                                                                                                                                            {'rate': 0.6, 'limit': 3}),
                                                               ('walls', ['info_screen', 'lcd_tv'], {'rate': 0.1, 'limit': 2}), ('lights', 4), ('spill', 3, PAPERS)]}, QUARTERS, {'r': 'cyan_terracotta'}),
        E('archive_stacks', 15, 17, 7, plan_text(15, 17), {'r': [('bank', ['filing_cabinet', 'filing_cabinet', 'store_shelf'], {'len': 7, 'count': 3}), ('walls', ['data_terminal', 'cold_wall_light'], W4),
                                                                ('lights', 4), ('spill', 6, PAPERS), ('cache',)]}, QUARTERS, post=(('cave', 5),)),
        E('data_core', 19, 19, 8, plan_text(19, 19, 'oct', cage=(4, 4)), {'X': [('rows', ['server_rack'], {'step': (2, 2), 'margin': 1, 'facing': 'north'}), ('lights', 3)],
                                                                          'r': [('ring', 7, ['research_computer', 'lab_console', None]), ('walls', ['data_terminal', 'info_screen', 'service_panel'], W4),
                                                                                ('lights', 4), ('spill', 4), ('cache',)]}, LABS, {'X': M + 'lab_floor_dark'}),
        E('analysis_deck', 21, 15, 8, plan_text(21, 15), {'P': [('center', ['research_table', 'research_table', 'research_table']), ('lights', 3)],
                                                           'r': [('line', 's', CONS, {'inset': 3}), ('walls', SCREENS, W4), ('lights', 4), ('spill', 5)]}, LABS, post=(('dais', 5, 2),)),
        E('imaging', 19, 13, 7, plan_text(19, 13, split=('+', 10, 'g', 6)), {'g': [('center', ['exam_table']), ('ring', 2, ['patient_monitor', 'medical_cart', 'iv_stand', None]), ('lights', 3),
                                                                                    ('blood', 1), ('body', ['corpse_patient'], {'rate': 0.4})],
                                                                              'r': [('bank', CONS, {'len': 3, 'count': 1}), ('walls', SCREENS, W4), ('lights', 4), ('spill', 3)]}, MEDICAL, door_x=5),
        E('chem_lab', 19, 15, 7, plan_text(19, 15, 'T'), {'r': [('bank', ['lab_bench'], {'len': 9, 'count': 1, 'tops': ['chemical_flasks', 'microscope', 'specimen_jars', None]}),
                                                               ('run', ['hazard_barrel', None, None, 'sample_cabinet', None, None, None], {'rate': 0.6, 'limit': 4}), ('walls', SCREENS, W4), ('lights', 4),
                                                               ('spill', 5, GLASSY), ('cache',)]}, LABS),
        E('cryo_bank', 15, 17, 7, plan_text(15, 17), {'r': [('bank', ['sample_cabinet'], {'len': 7, 'count': 3}), ('walls', ['cold_wall_light'], W4), ('lights', 5), ('spill', 3, GLASSY), ('cache',)]}, LABS),
        E('security_post', 15, 15, 7, plan_text(15, 15, 'oct'), {'r': [('ring', 2, ['lab_console', 'lab_console', 'research_computer']), ('run', ['weapon_rack', 'locker', None, None, 'ammo_crate', None, None],
                                                                                                                                         {'rate': 0.7, 'limit': 4}),
                                                                      ('walls', ['info_screen', 'security_camera', 'info_screen_broken'], {'rate': 0.16, 'limit': 5}), ('lights', 4), ('spill', 3),
                                                                      ('cache', STORAGE), ('body', ['corpse_guard'], {'rate': 0.5})]}, STORAGE),
        E('medbay', 21, 15, 7, plan_text(21, 15, 'L'), {'r': [('rows', ['field_bed', 'field_bed_bloody', 'exam_table', None], {'step': (3, 4), 'margin': 2, 'facing': 'north'}),
                                                             ('run', ['medical_cart', None, 'patient_monitor', None, None, 'sample_cabinet', None, None], {'rate': 0.6, 'limit': 5}), ('walls', SCREENS, W4),
                                                             ('lights', 4), ('blood', 2), ('spill', 4, GLASSY), ('body', ['corpse_patient', 'corpse_doctor'])]}, MEDICAL, {'r': 'white_concrete'}, door_x=5),
        E('workshop', 17, 13, 7, plan_text(17, 13), {'r': [('bank', ['military_workbench', 'metal_table', 'generator', None], {'len': 5, 'count': 1}),
                                                          ('run', ['store_shelf', None, 'oil_drum', None, None, 'locker', None], {'rate': 0.6, 'limit': 4}), ('walls', ['service_panel', 'cold_wall_light'], W4),
                                                          ('lights', 4), ('spill', 4, ('debris', 'scattered_papers')), ('cache', STORAGE)]}, STORAGE, post=(('cave', 5),)),
        E('washroom', 13, 8, 7, RESTROOM, {'w': [('run', ['kitchen_sink', None, 'kitchen_sink', None, None], {'rate': 0.9, 'limit': 3}), ('lights', 3), ('spill', 2)], 't': [('stall',)]}, QUARTERS,
          {'w': 'white_concrete', 't': 'white_concrete'}, door_x=6),
        E('collapsed_office', 17, 13, 7, plan_text(17, 13), {'r': [('pool', 2), ('walls', ['info_screen_broken', 'emergency_lamp'], W4), ('lights', 4), ('spill', 8, ('debris', 'scattered_papers', 'broken_glass')),
                                                                  ('body', ['corpse_rubble', 'corpse_scientist'])]}, QUARTERS, post=(('cave', 8, 'always'),)),
        E('tank_gallery', 19, 11, 7, GALLERY, {'u': VIEWER, 'G': [('rows', TANKS, {'step': (2, 2), 'margin': 1, 'facing': 'north'}), ('lights', 5), ('spill', 4, GLASSY)]}, LABS, door_x=9),
        E('sample_vault', 15, 15, 7, plan_text(15, 15, 'oct', cage=(3, 3)), {'X': [('rows', ['sample_cabinet', 'specimen_case'], {'step': (2, 2), 'margin': 1, 'facing': 'north'}), ('lights', 2)],
                                                                             'r': [('ring', 6, ['research_computer', None, 'medical_crate']), ('walls', SCREENS, W4), ('lights', 4), ('spill', 3, GLASSY),
                                                                                   ('cache',)]}, LABS),
        E('open_lab', 27, 21, 9, plan_text(27, 21, 'L'), {'r': [('islands', {'run': 3, 'step': (7, 5), 'margin': 4, 'end': ['research_computer', 'medical_cart', 'specimen_case']}),
                                                               ('bank', ['sample_cabinet', 'sample_cabinet', None], {'len': 5, 'count': 1}), ('walls', SCREENS, {'rate': 0.1, 'height': 5, 'limit': 9}),
                                                               ('lights', 4), ('spill', 10), ('cache',), ('body', ['corpse_scientist'], {'rate': 0.5})]}, LABS, hall=True, door_x=6),
        E('specimen_ring', 25, 25, 11, plan_text(25, 25, 'oct'), {'P': [('ring', 3, TANKS), ('lights', 3)],
                                                                   'r': [('ring', 8, CONS + ['research_computer']), ('walls', SCREENS, {'rate': 0.1, 'height': 5, 'limit': 10}), ('lights', 4), ('spill', 8, GLASSY),
                                                                         ('cache',)]}, LABS, hall=True, post=(('dais', 4, 4),)),
        E('ring_lab', 27, 27, 9, plan_text(27, 27, cage=(6, 6)), {'X': [('bank', ['lab_bench'], {'len': 7, 'count': 2, 'tops': ['microscope', 'chemical_flasks', 'specimen_jars', None]}), ('lights', 3),
                                                                        ('body', ['corpse_scientist', 'corpse_doctor'])],
                                                                  'r': [('ring', 10, CONS + ['research_computer', 'sample_cabinet']), ('line', 's', ['sample_cabinet', None, None, 'specimen_tank', None], {'inset': 3}),
                                                                        ('walls', SCREENS, {'rate': 0.1, 'height': 5, 'limit': 10}), ('lights', 4), ('spill', 10)]}, LABS, {'X': M + 'lab_floor_dark'}, hall=True),
    ],
    2: [
        E('pod_ring', 17, 17, 9, plan_text(17, 17, 'oct'), {'r': [('platform',), ('ring', 5, PODS), ('walls', DIM, {'rate': 0.1, 'height': 5, 'limit': 5}), ('lights', 5), ('spill', 6, GLASSY), ('blood', 2)]}, MEDICAL),
        E('pod_bank', 19, 15, 9, plan_text(19, 15), {'r': [('bank', PODS, {'len': 7, 'count': 2}), ('walls', DIM, {'rate': 0.1, 'height': 5, 'limit': 5}), ('lights', 5), ('spill', 6, GLASSY), ('blood', 2)]}, MEDICAL),
        E('pod_gallery', 19, 11, 8, GALLERY, {'u': VIEWER, 'G': [('rows', PODS, {'step': (3, 2), 'margin': 1, 'facing': 'north'}), ('lights', 6), ('spill', 5, GLASSY), ('blood', 2)]}, MEDICAL, door_x=9),
        E('surgery', 17, 17, 8, plan_text(17, 17, 'oct'), {'P': [('center', ['exam_table', 'exam_table']), ('blood', 2)],
                                                            'r': [('ring', 6, ['medical_cart', 'patient_monitor', 'privacy_screen_stained', 'sample_cabinet']),
                                                                  ('walls', DIM, W4), ('lights', 4), ('blood', 3), ('spill', 5, ('blood_pool', 'broken_glass', 'scattered_papers')),
                                                                  ('body', ['corpse_patient', 'corpse_doctor', 'corpse_torso'])]}, MEDICAL, {'r': M + 'lab_floor'}, post=(('dais', 3, 2),)),
        E('control_deck', 21, 15, 8, plan_text(21, 15), {'P': [('bank', CONS, {'len': 9, 'count': 1}), ('lights', 3)],
                                                          'r': [('walls', ['info_screen', 'info_screen_broken', 'data_terminal'], {'rate': 0.16, 'height': 4, 'limit': 7}),
                                                                ('line', 's', ['research_computer', None, None], {'inset': 3}), ('lights', 4), ('spill', 5), ('cache',),
                                                                ('body', ['corpse_slumped_doctor', 'corpse_scientist'], {'rate': 0.5})]}, LABS, post=(('dais', 6, 2),)),
        E('observation', 17, 14, 8, OBSERVE, f_observation, MEDICAL, door_x=4),
        E('decon', 19, 13, 8, plan_text(19, 13, 'L'), {'r': [('center', ['ibc_tank', 'ibc_tank']), ('run', ['portable_sink', None, 'locker', 'locker', None, 'hazard_barrel', None, 'medical_crate', None],
                                                                                                    {'rate': 0.7, 'limit': 7}),
                                                            ('walls', ['emergency_lamp', 'biohazard_sign', 'service_panel'], {'rate': 0.14, 'limit': 4}), ('lights', 5),
                                                            ('spill', 5, ('blood_pool', 'debris', 'scattered_papers')), ('body', ['corpse_hazmat', 'body_bag'])]}, MEDICAL, door_x=5),
        E('morgue', 15, 17, 8, plan_text(15, 17), {'r': [('rows', ['body_bag', 'body_bag', None], {'step': (3, 3), 'margin': 3, 'facing': 'north'}), ('walls', DIM, W4), ('lights', 6),
                                                        ('spill', 5, ('blood_pool', 'debris', 'scattered_papers')), ('run', ['medical_cart', None, None, 'sample_cabinet', None, None], {'rate': 0.5, 'limit': 3})]},
          MEDICAL),
        E('vault', 15, 15, 8, plan_text(15, 15, 'oct'), {'P': [('chest', RARE)], 'r': [('ring', 5, PODS), ('walls', DIM, W4), ('lights', 5), ('spill', 4, GLASSY), ('body', ['corpse_scientist'])]}, RARE,
          post=(('dais', 1, 1),)),
        E('wrecked_lab', 17, 15, 8, plan_text(17, 15), {'r': [('bank', ['lab_console_broken', 'research_table', None], {'len': 5, 'count': 1}), ('ring', 4, ['stasis_pod_broken', None, None]),
                                                             ('walls', ['emergency_lamp', 'info_screen_broken'], W4), ('lights', 5), ('spill', 10, ('debris', 'broken_glass', 'blood_pool', 'debris')),
                                                             ('body', ['corpse_scientist', 'corpse_rubble'])]}, LABS, post=(('cave', 8, 'always'),)),
        E('specimen_vault', 21, 15, 8, plan_text(21, 15, 'T'), {'r': [('rows', TANKS + [None], {'step': (3, 3), 'margin': 2, 'facing': 'north'}), ('walls', DIM, W4), ('lights', 5), ('spill', 6, GLASSY),
                                                                     ('cache',)]}, LABS),
        E('monitor_nook', 11, 11, 8, plan_text(11, 11, 'oct'), {'r': [('ring', 2, CONS), ('walls', ['info_screen', 'info_screen_broken', 'data_terminal'], {'rate': 0.2, 'limit': 4}), ('lights', 4),
                                                                     ('spill', 3), ('cache',)]}, LABS),
        E('server_core', 17, 17, 8, plan_text(17, 17, cage=(4, 4)), {'X': [('rows', ['server_rack'], {'step': (2, 2), 'margin': 1, 'facing': 'north'}), ('lights', 3)],
                                                                     'r': [('ring', 7, ['research_computer', 'lab_console_broken', None]), ('walls', DIM, W4), ('lights', 5), ('spill', 4), ('cache',)]}, LABS),
        E('director_lab', 21, 13, 8, plan_text(21, 13, split=('+', 12, 'g', 6)), {'r': [('bank', ['lab_bench'], {'len': 7, 'count': 1, 'tops': ['microscope', 'chemical_flasks', 'specimen_jars', None]}),
                                                                                         ('walls', DIM, W4), ('lights', 4), ('spill', 4, GLASSY)],
                                                                                   'g': [('pool', 1), ('walls', ['info_screen', 'data_terminal'], {'rate': 0.2, 'limit': 2}), ('lights', 3), ('cache',)]}, LABS,
          {'g': 'gray_wool'}, door_x=6),
        E('holding', 19, 15, 8, plan_text(19, 15, cage=(5, 3)), {'X': [('rows', ['field_bed', 'field_bed_bloody', None], {'step': (3, 3), 'margin': 1, 'facing': 'north'}), ('blood', 2),
                                                                       ('body', ['corpse_patient', 'body_bag'])],
                                                                 'r': [('ring', 6, ['lab_console', 'patient_monitor', None, 'medical_cart']), ('walls', DIM, W4), ('lights', 5), ('spill', 5, GLASSY)]}, MEDICAL),
        E('test_chamber', 27, 23, 14, chamber_text(), f_chamber, LABS, {'X': M + 'lab_floor'}, hall=True),
        E('core_lab', 25, 19, 10, plan_text(25, 19, 'oct'), {'r': [('platform',), ('ring', 4, CONS + ['lab_console']), ('ring', 7, PODS + [None]), ('walls', DIM, {'rate': 0.1, 'height': 5, 'limit': 8}),
                                                                  ('lights', 5), ('spill', 10, GLASSY), ('blood', 3)]}, LABS, hall=True),
        E('ring_ward', 27, 27, 10, plan_text(27, 27, cage=(6, 6)), {'X': [('platform',), ('ring', 4, PODS), ('blood', 3), ('lights', 4)],
                                                                    'r': [('ring', 10, CONS + ['research_computer', 'stasis_pod_empty']), ('walls', DIM, {'rate': 0.1, 'height': 5, 'limit': 10}), ('lights', 5),
                                                                          ('spill', 12, GLASSY), ('cache',)]}, LABS, {'X': M + 'lab_floor'}, hall=True),
    ],
}


def build_level(level):
    for v in (0, 1, 2, 3):
        corridor(level, 'main_%d' % v, True, v, seed=level * 100 + 10 + v, collapse=v == 3)
    for v in (0, 1, 2, 3):
        corridor(level, 'corridor_%d' % v, False, v, seed=level * 100 + 20 + v, collapse=v in (1, 3))
    dead_end(level, 'main_collapse', True, level * 100 + 40)
    dead_end(level, 'corridor_collapse', False, level * 100 + 41)
    node(level, 'main_cross', [('north', MAIN), ('south', MAIN), ('west', CORR), ('east', CORR)], True, seed=level * 100 + 30)
    node(level, 'corner', [('north', CORR), ('east', CORR)], seed=level * 100 + 31)
    node(level, 'tee', [('north', CORR), ('east', CORR), ('west', CORR)], seed=level * 100 + 32)
    for name, kind in (('main_end', MAIN), ('corridor_end', CORR), ('door_end', DOOR), ('gate_end', GATE)):
        plug(level, name, kind)
    wreck = WRECK[FLOORPAL[level]]
    for k, e in enumerate(CATALOG[level]):
        for v, (suffix, damage) in enumerate((('', wreck[0]), ('_b', wreck[1]))):
            text = N.mirror(e['text']) if v else e['text']
            dx = e['door_x'] if e['door_x'] is not None else e['w'] // 2
            room(level, e['name'] + suffix, e['w'], e['d'], e['h'], text, e['fill'], GATE if e['hall'] else DOOR, e['w'] - 1 - dx if v else dx, seed=level * 1000 + k * 10 + v,
                 floors=e['floors'], loot=e['loot'], wreck=damage, post=e['post'])
            (HALLS if e['hall'] else ROOMS)[level].append((e['name'] + suffix, 2 if not v else 1))


def approach(seed=2450):
    W, D, H = 13, 27, 9
    p = Lab('b2/approach', W, H + 1, D, 4, seed)
    r = p.plan(0, H, 0, 0, shell(W, D, 'q'))[0]
    p.gate(6, 0, 'north', GATE, None)
    p.gate(6, D - 1, 'south', BOSS, pool('arena'), priority=3)
    p.strip(0, [(x, z) for x in (5, 6, 7) for z in range(D)])
    for z in (8, 18):
        for x in range(1, W - 1):
            side = abs(x - 6) > 2
            for dy in range(1, H):
                if side or dy >= 6:
                    p.set(x, dy, z, M + ('tech_panel_lit' if dy == 3 else 'board_concrete'))
            p.no_furniture.add((x, z))
    for z in (3, 5, 11, 13, 15, 21, 23):
        for x, f in ((1, 'east'), (W - 2, 'west')):
            name = p.R.choice(PODS + ['stasis_pod_broken'])
            if p.put(r, name, x, z, f):
                p.set(x, 0, z, M + 'lab_floor_accent')
    for name, x, z, f in (('corpse_scientist', 5, 12, 'east'), ('corpse_guard', 8, 14, 'north'), ('body_bag', 3, 20, 'north'), ('medical_crate', 9, 20, 'west'),
                          ('corpse_slumped_doctor', 1, 9, 'east')):
        p.add(r, name, x, z, f)
    for z in (4, 12, 22):
        p.mount('cold_wall_light', 1, 5, z, 'east')
        p.mount('emergency_lamp', W - 2, 5, z + 1, 'west')
    p.mount('info_screen_broken', 1, 3, 14, 'east')
    p.mount('radiation_sign', W - 2, 3, 24, 'west')
    p.mount('biohazard_sign', 1, 3, 24, 'east')
    p.panels(H, r.cells, step=6, dead=0.5)
    p.spill(r, 10, ('blood_pool', 'broken_glass', 'debris', 'scattered_papers', 'shell_casings'))
    return p.deliver()


def hub(seed=2500):
    W, D, C, CZ, B1, TOP = 33, 41, 16, 24, 28, 46
    p = Lab('core', W, TOP + 1, D, 4, seed)

    def ring(x, z):
        return max(abs(x - C), abs(z - CZ))
    hall = {(x, z) for x in range(W) for z in range(D) if ring(x, z) <= 15}
    for x, z in hall:
        r = ring(x, z)
        for y in range(1, TOP - 1):
            p.blocks.pop((x, y, z), None)
        p.set(x, 0, z, M + ('lab_floor' if r in (4, 5) else 'lab_floor_accent' if r == 7 else 'lab_floor' if r == 11 else 'lab_floor_dark'))
        lit = r <= 10 and (x - C) % 4 == 0 and (z - CZ) % 4 == 0 and r > 2
        p.set(x, TOP - 1, z, M + ('light_panel' if lit else 'tech_panel_dark'))
    for x in range(W):
        for z in range(8, D):
            if ring(x, z) != 16:
                continue
            rib = (x + z) % 6 == 0
            for y in range(1, TOP - 1):
                if y < B1:
                    b = 'board_concrete' if rib else 'tech_panel_lit' if y == 3 else 'tech_panel_vent' if y == 1 else 'tech_panel_dark' if y < 14 else 'tech_panel'
                else:
                    k = y - B1
                    b = 'tech_panel' if rib or k in (1, TOP - 2 - B1) else 'lab_panel_blue' if k == 3 else 'lab_panel'
                p.set(x, y, z, M + b)
    for x, z in hall:
        r = ring(x, z)
        if r >= 11:
            p.set(x, B1, z, M + ('lab_floor_dark' if r == 13 else 'lab_floor'))
            p.set(x, B1 - 1, z, M + ('light_panel' if r == 13 and (x + z) % 5 == 0 else 'tech_panel_dark'))
        if r == 11:
            if not (x == C - 11 and z in (CZ - 10, CZ - 9)):
                p.set(x, B1 + 1, z, M + 'observation_glass')
            if (x - C) % 5 == 0 and (z - CZ) % 5 == 0 or abs(x - C) == 11 and abs(z - CZ) == 11:
                for y in range(1, B1 - 1):
                    p.set(x, y, z, M + ('board_concrete_stained' if y < 3 else 'board_concrete'))
        if r <= 2:
            for y in range(1, TOP - 1):
                rim = r == 2
                b = 'tech_panel_lit' if rim and y % 6 == 3 else 'light_panel' if rim and y % 12 == 9 and (x + z) % 2 == 0 else 'tech_panel_vent' if rim and y % 6 == 0 else 'tech_panel_dark'
                p.set(x, y, z, M + b)
        if r == 3 and (abs(x - C) == 3) and (abs(z - CZ) == 3):
            for y in range(1, TOP - 1):
                p.set(x, y, z, 'polished_deepslate_wall')
    for i in range(17):
        x = C - 8 + i
        for z in (CZ - 10, CZ - 9):
            p.set(x, B1 - 1 - i, z, M + 'tech_panel')
            p.stairs(x, B1 - i, z, 'west', block='polished_deepslate_stairs')
    for x in (C - 10, C - 9):
        for z in (CZ - 10, CZ - 9):
            p.set(x, B1, z, M + 'lab_floor')
            p.set(x, B1 - 1, z, M + 'tech_panel')
    for x in (C + 9, C + 10):
        for z in (CZ - 10, CZ - 9):
            for y in range(1, 12):
                p.set(x, y, z, M + ('board_concrete' if y < 11 else 'tech_panel'))
    for j in range(11):
        z = CZ - 8 + j
        for x in (C + 9, C + 10):
            if 10 - j >= 1:
                p.set(x, 10 - j, z, M + 'tech_panel')
            p.stairs(x, 11 - j, z, 'north', block='polished_deepslate_stairs')
    for x in range(1, 9):
        for z in range(1, 7):
            for y in range(B1 + 1, TOP + 1):
                p.blocks.pop((x, y, z), None)
    for x in (1, 2):
        for z in (7, 8):
            for y in (B1 + 1, B1 + 2, B1 + 3):
                p.blocks.pop((x, y, z), None)
            p.set(x, B1, z, M + 'lab_floor')
    p.ustair(1, 1, [(B1, 6), (B1 + 6, 6), (B1 + 12, 6)], 3, 8, tread='polished_andesite_stairs', deck='smooth_stone')
    for y in range(B1 + 1, TOP + 1):
        for x in range(0, 10):
            for z in range(0, 8):
                if (x in (0, 9) or z in (0, 7)) and p.get(x, y, z) in ('stone', 'deepslate'):
                    p.set(x, y, z, M + ('board_concrete_stained' if y % 6 == 0 or p.n(x + y, z, 3, 5) > 0.8 else 'board_concrete'))
    for y in range(B1 + 4, TOP - 1, 6):
        p.mount('cold_wall_light', 8, y, 3, 'west')
    p.entry = (1, B1 + 1, 3)
    p.gate(0, CZ, 'west', MAIN, pool('b1/main'), y=B1, frame=False)
    p.gate(W - 1, CZ, 'east', MAIN, pool('b1/main'), y=B1, priority=1, frame=False)
    p.gate(C, D - 1, 'south', GATE, pool('b1/halls'), y=B1)
    p.gate(W - 1, CZ, 'east', GATE, pool('b2/approach'), y=0, priority=3)
    p.gate(0, CZ, 'west', MAIN, pool('b2/main'), y=0, frame=False)
    p.gate(C, D - 1, 'south', MAIN, pool('b2/main'), y=0, frame=False)

    def stand(name, x, y, z, f, tall=1):
        if all(p.get(x, y + k, z) is None for k in range(tall)) and full(p.get(x, y - 1, z)):
            p.mod(name, x, y, z, f)
            p.keep |= {(x, y + k, z) for k in range(tall)}
            return True
        return False
    for dx, dz, f in ((-4, 0, 'west'), (4, 0, 'east'), (0, -4, 'north'), (0, 4, 'south'), (-4, -2, 'west'), (4, 2, 'east'), (2, -4, 'north'), (-2, 4, 'south')):
        stand('lab_console_broken' if p.chance(0.4) else 'lab_console', C + dx, 1, CZ + dz, f)
    for dx, dz, f in ((-6, -6, 'east'), (6, 6, 'west'), (-6, 6, 'east'), (6, -6, 'west'), (-7, 0, 'east'), (0, 7, 'north')):
        if stand(p.R.choice(PODS), C + dx, 1, CZ + dz, f, 3):
            p.set(C + dx, 0, CZ + dz, M + 'lab_floor_accent')
    for name, x, z, f in (('corpse_scientist', C - 5, CZ + 3, 'north'), ('body_bag', C + 3, CZ + 8, 'east'), ('medical_crate', C - 12, CZ + 12, 'east'), ('ibc_tank', C - 13, CZ + 12, 'east'),
                          ('supply_crate_blue', C + 12, CZ + 13, 'west'), ('medical_cart', C + 13, CZ - 12, 'west'), ('corpse_guard', C - 3, CZ - 12, 'east'),
                          ('hazard_barrel', C - 13, CZ - 13, 'east'), ('research_computer', C + 13, CZ + 5, 'west')):
        stand(name, x, 1, z, f)
    for name, x, z, f in (('metal_bench', C - 14, CZ - 4, 'east'), ('metal_bench', C - 14, CZ - 3, 'east'), ('lab_console', C + 12, CZ + 3, 'east'), ('lab_console', C + 12, CZ + 5, 'east'),
                          ('research_computer', C - 3, CZ + 12, 'south'), ('specimen_case', C + 14, CZ - 13, 'west'), ('medical_cart', C - 14, CZ + 13, 'east'),
                          ('lab_console_broken', C + 3, CZ - 12, 'north'), ('trash_bin', C + 14, CZ + 14, 'west'), ('corpse_scientist', C + 13, CZ + 9, 'north')):
        stand(name, x, B1 + 1, z, f)
    count = 0
    for x in range(1, W - 1):
        for z in range(9, D - 1):
            if ring(x, z) != 15:
                continue
            for f, (dx, dz) in STEP.items():
                if ring(x - dx, z - dz) == 16 and (x + z) % 5 == 0:
                    for y, name in ((5, 'cold_wall_light'), (15, 'cold_wall_light'), (B1 + 4, 'cold_wall_light' if (x + z) % 10 else 'info_screen'), (B1 + 11, 'cold_wall_light')):
                        count += p.mount(name, x, y, z, f)
    for _ in range(34):
        x, z = p.R.choice(sorted(hall))
        y = 1 if p.chance(0.6) else B1 + 1
        if p.get(x, y, z) is None and full(p.get(x, y - 1, z)) and ring(x, z) > 3:
            p.mod(p.R.choice(['debris', 'broken_glass', 'blood_pool', 'scattered_papers', 'scattered_papers']), x, y, z, p.R.choice(HORIZ))
    p.vertical(0, TOP, 0, 'up', None)
    report = p.deliver()
    import player
    blocks = {k: v for k, v in p.blocks.items() if v[0] not in ('air', 'jigsaw')}
    seen, jumps = player.explore(blocks, (1, TOP + 1, 3))
    floor = sum(1 for x, z, h in seen if abs(h - 1) < 0.01)
    deck = sum(1 for x, z, h in seen if abs(h - B1 - 1) < 0.01)
    print('  hub: from surface landing reached balcony cells %d, atrium floor cells %d, wall lights %d' % (deck, floor, count))
    return report


def yard(seed=2600):
    S, SY, OX, OZ = 61, 13, 10, 12
    p = Lab('surface', S, SY, S, 0, seed, solid=False)
    p.loot = STORAGE
    lot = (OX - 2, OZ - 2, OX + 26, OZ + 16)
    depot = (40, 43, 54, 53)
    shed = (7, 44, 13, 50)
    booth = (22, 4, 26, 8)

    def within(b, x, z, pad=0):
        return b[0] - pad <= x <= b[2] + pad and b[1] - pad <= z <= b[3] + pad

    def ground(x, z):
        n = p.n(x, z, 4)
        if x < 3 or x > S - 4 or z < 3 or z > S - 4:
            return 'grass_block' if n < 0.7 else 'coarse_dirt'
        if any(within(b, x, z) for b in (lot, depot, shed, booth)):
            return 'smooth_stone'
        if 28 <= x <= 34 and z < lot[1]:
            return 'gravel' if n > 0.86 else 'gray_concrete'
        if 28 <= x <= 34 and z > lot[3] or 36 <= z <= 42 and 28 <= x <= 54:
            return 'gravel' if n > 0.8 else 'gray_concrete'
        if 46 <= x <= 56 and 8 <= z <= 30:
            return 'gravel' if n > 0.8 else 'gray_concrete'
        return 'coarse_dirt' if n > 0.74 else 'gravel' if n > 0.5 else 'grass_block'
    p.ground(ground)
    H = 6

    def roof(b, g):
        for x in range(b[0] - 1, b[2] + 2):
            for z in range(b[1] - 1, b[3] + 2):
                inside = within(b, x, z)
                p.set(x, H, z, M + 'board_concrete' if not inside or g.rows[z - b[1]][x - b[0]] == '#' else 'smooth_stone')
                if not inside:
                    p.set(x, H + 1, z, M + ('board_concrete_stained' if p.chance(0.3) else 'board_concrete'))

    def windows(b, side, skip=()):
        cells = [(x, b[1] if side == 'n' else b[3]) for x in range(b[0] + 2, b[2] - 1)] if side in 'ns' else [(b[0] if side == 'w' else b[2], z) for z in range(b[1] + 2, b[3] - 1)]
        for k, (x, z) in enumerate(cells):
            if k % 6 != 5 and (x, z) not in skip and p.get(x, 1, z) not in (None, 'air') and full(p.get(x, 1, z)):
                for dy in (3, 4):
                    p.set(x, dy, z, 'glass_pane')
    g = shell(29, 19, 'c')
    g.fill(1, 1, 12, 10, 's').v(13, 0, 11).put('O', (13, 5), (13, 6)).h(11, 1, 27)
    g.fill(1, 12, 7, 17, 'g').v(8, 11, 18).fill(9, 12, 18, 17, 'o').v(19, 11, 18).fill(20, 12, 27, 17, 'x')
    g.put('D', (4, 11), (15, 11), (23, 11)).put('O', (20, 0), (21, 0))
    rooms = p.plan(0, H, lot[0], lot[1], g, floors={'g': 'gray_wool', 'o': 'light_gray_wool'})
    R = {r.kind: r for r in rooms}
    roof(lot, g)
    windows(lot, 'n', skip={(lot[0] + k, lot[1]) for k in (19, 20, 21, 22)})
    windows(lot, 's')
    windows(lot, 'e')
    for x in range(lot[0] + 18, lot[0] + 24):
        for dz in (1, 2):
            p.set(x, H - 1, lot[1] - dz, M + 'board_concrete')
    for x in (lot[0] + 18, lot[0] + 23):
        for dy in range(1, H - 1):
            p.set(x, dy, lot[1] - 2, M + 'board_concrete')
    lobby, stair = R['c'], R['s']
    for x in range(lot[0] + 17, lot[0] + 22):
        p.add(lobby, 'kitchen_counter', x, lot[1] + 7, 'north')
    p.add(lobby, 'office_chair', lot[0] + 19, lot[1] + 8, 'north')
    p.item(lobby, 'computer_monitor', lot[0] + 19, lot[1] + 7, 'south', dy=2, lit='false')
    p.wall_run(lobby, ['metal_bench', None, None, 'vending_machine', None, None, 'trash_bin', None, None, 'fern', None], rate=0.6, limit=6)
    p.mount('info_screen_broken', lot[2] - 1, 3, lot[1] + 5, 'west')
    p.mount('security_camera', lot[0] + 24, 4, lot[1] + 1, 'south')
    p.mount('poster_evacuate', lot[0] + 20, 3, lot[1] + 10, 'north')
    for r in (R['g'], R['o'], R['x']):
        arch.furnish(p, r)
    p.add(R['x'], 'chest', lot[2] - 1, lot[3] - 1, 'west')
    for x in range(OX + 2, OX + 9):
        for z in range(OZ + 1, OZ + 7):
            p.blocks.pop((x, 0, z), None)
            p.keep.add((x, 0, z))
            p.no_furniture.add((x, z))
    for z in range(OZ + 1, OZ + 7):
        p.stairs(OX + 1, 0, z, 'west', block='polished_andesite_stairs')
        p.no_furniture |= {(OX + 1, z), (OX, z), (OX - 1, z)}
    rail = [(x, OZ) for x in range(OX + 1, OX + 10)] + [(x, OZ + 7) for x in range(OX + 1, OX + 10)] + [(OX + 9, z) for z in range(OZ, OZ + 8)]
    for x, z in rail:
        if (x, z) in stair.cells:
            p.set(x, 1, z, 'polished_deepslate_wall')
            p.no_furniture.add((x, z))
    p.mount('radiation_sign', lot[0] + 3, 3, lot[1] + 1, 'south')
    p.mount('data_terminal', lot[0] + 12, 2, lot[1] + 2, 'west')
    p.mount('emergency_lamp', lot[0] + 8, 4, lot[1] + 1, 'south')
    p.mount('info_screen', lot[0] + 1, 3, lot[1] + 9, 'east')
    p.add(stair, 'corpse_guard', lot[0] + 11, lot[1] + 9, 'north')
    p.lights(lobby)
    p.lights(stair, step=4)
    p.mess(lobby, papers=4, blood=1, bodies=0)
    for x, z, name in ((lot[0] + 3, lot[1] + 14, 'generator'), (lot[0] + 16, lot[1] + 14, 'ac_unit'), (lot[2] - 3, lot[1] + 3, 'ac_unit'), (lot[2] - 6, lot[1] + 8, 'satellite_dish')):
        p.mod(name, x, H + 1, z, 'north')
        p.keep.add((x, H + 1, z))
    use(p, 0)
    gd = shell(15, 11, 'W')
    gd.put('O', (0, 4), (0, 5), (0, 6))
    dep = p.plan(0, H, depot[0], depot[1], gd)[0]
    roof(depot, gd)
    windows(depot, 's')
    apply(p, dep, [('line', 's', ['military_workbench', 'metal_table', None, 'locker', 'store_shelf']), ('line', 'e', ['oil_drum', 'hazard_barrel', None, 'generator', None], {'inset': 1}),
                   ('center', ['supply_crate_blue', 'medical_crate']), ('lights', 5), ('spill', 4, ('debris', 'scattered_papers')), ('cache', STORAGE)])
    gs = shell(7, 7, 'E')
    gs.put('D', (3, 0))
    sh = p.plan(0, H - 1, shed[0], shed[1], gs)[0]
    for x in range(shed[0], shed[2] + 1):
        for z in range(shed[1], shed[3] + 1):
            p.set(x, H - 1, z, M + 'board_concrete')
    apply(p, sh, [('run', ['store_shelf', None, 'hazard_barrel', 'jerry_can', None, 'locker'], {'rate': 0.9, 'limit': 6}), ('lights', 3), ('cache', STORAGE)])
    gb = shell(5, 5, 'g')
    gb.put('D', (2, 4))
    bo = p.plan(0, H - 1, booth[0], booth[1], gb)[0]
    for x in range(booth[0], booth[2] + 1):
        for z in range(booth[1], booth[3] + 1):
            p.set(x, H - 1, z, M + 'board_concrete')
    for x in (booth[0] + 1, booth[0] + 2, booth[0] + 3):
        for dy in (2, 3):
            p.set(x, dy, booth[1], 'glass_pane')
    for z in (booth[1] + 1, booth[1] + 2):
        for dy in (2, 3):
            p.set(booth[2], dy, z, 'glass_pane')
    p.desk(bo, booth[0] + 1, booth[1] + 1, 'south')
    panels = ['concrete_panel', 'concrete_panel', 'concrete_panel_stained', 'concrete_panel_cracked', 'concrete_panel_mossy']
    for k in range(4, S - 4):
        for x, z in ((k, 4), (k, S - 5), (4, k), (S - 5, k)):
            if z == 4 and 28 <= x <= 34 or within(booth, x, z):
                continue
            gap = p.n(x, z, 6, 77) > 0.87
            for dy in range(1, 1 if gap else (3 if p.n(x, z, 3, 78) > 0.8 else 4)):
                p.set(x, dy, z, M + p.R.choice(panels))
            p.no_furniture.add((x, z))
    for x in (27, 35):
        for dy in range(1, 5):
            p.set(x, dy, 4, M + 'board_concrete')
    for name, x, z, f in (('suv_black', 48, 10, 'south'), ('suv_black_burnt', 52, 16, 'north'), ('suv_black', 48, 22, 'south'), ('military_truck', 54, 24, 'north')):
        cells = N.park(p, name, x, z, f)
    for x, z, name in ((6, 32, 'hazard_barrel'), (6, 33, 'oil_drum'), (37, 45, 'supply_crate_blue'), (37, 46, 'supply_crate_blue'), (38, 46, 'medical_crate'),
                       (32, 7, 'concrete_barrier'), (33, 7, 'concrete_barrier'), (27, 8, 'traffic_cone'), (36, 40, 'corpse_soldier'), (12, 30, 'satellite_dish'),
                       (20, 46, 'ibc_tank'), (21, 46, 'ibc_tank'), (10, 34, 'dumpster')):
        p.prop(name, x, 1, z, 'north')
    p.prop('searchlight', 6, 1, 6, 'south')
    p.prop('searchlight', S - 7, 1, S - 7, 'north')
    p.grow(0.2)
    p.entry = (31, 1, 6)
    p.vertical(OX, 0, OZ, 'down', pool('core'), priority=1)
    report = p.deliver()
    import player
    blocks = {k: v for k, v in p.blocks.items() if v[0] not in ('air', 'jigsaw')}
    seen, jumps = player.explore(blocks, p.entry)
    print('  surface: stair head reached %s, depot %s, shed %s, cells %d' % (any((x, z) == (OX + 1, OZ + 3) for x, z, h in seen), any(within(depot, x, z, -2) for x, z, h in seen),
                                                                              any((x, z) == (shed[0] + 3, shed[1] + 3) for x, z, h in seen), len(seen)))
    return report


def write_pools():
    import json
    base = os.path.join(N.DATA, 'worldgen/template_pool', ROOT.rstrip('/'))
    pools = {'start': ('minecraft:empty', [('surface', 1)]), 'core': ('minecraft:empty', [('core', 1)]), 'arena': ('minecraft:empty', [('arena', 1)]),
             'b2/approach': ('minecraft:empty', [('b2/approach', 1)])}
    for lv in LEVELS:
        k = 'b%d/' % lv
        pools[k + 'main'] = (pool(k + 'main_ends'), [(k + 'main_0', 3), (k + 'main_1', 3), (k + 'main_2', 3), (k + 'main_3', 2), (k + 'main_cross', 2)])
        pools[k + 'corridors'] = (pool(k + 'corridor_ends'), [(k + 'corridor_0', 3), (k + 'corridor_1', 3), (k + 'corridor_2', 3), (k + 'corridor_3', 2), (k + 'corner', 2), (k + 'tee', 2)])
        pools[k + 'rooms'] = (pool(k + 'door_fill'), [(k + n, w) for n, w in ROOMS[lv]])
        pools[k + 'halls'] = (pool(k + 'gate_fill'), [(k + n, w) for n, w in HALLS[lv]])
        pools[k + 'door_fill'] = ('minecraft:empty', [(k + n, w * 2) for n, w in ROOMS[lv]] + [(k + 'door_end', 1)])
        pools[k + 'gate_fill'] = ('minecraft:empty', [(k + n, w * 2) for n, w in HALLS[lv]] + [(k + 'gate_end', 1)])
        pools[k + 'main_ends'] = ('minecraft:empty', [(k + 'main_collapse', 2), (k + 'main_end', 1)])
        pools[k + 'corridor_ends'] = ('minecraft:empty', [(k + 'corridor_collapse', 2), (k + 'corridor_end', 1)])
    for key, (fallback, elements) in pools.items():
        path = os.path.join(base, key + '.json')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        json.dump({'fallback': fallback, 'elements': [{'weight': w, 'element': {'element_type': 'minecraft:single_pool_element', 'location': pool(n),
                   'processors': 'minecraft:empty', 'projection': 'rigid'}} for n, w in elements]}, open(path, 'w'), indent=2)
    return pools


def report(pools, depth, reach, seeds=(1, 2, 3, 4)):
    N.ROOT = ROOT
    plans = []
    for seed in seeds:
        placed, open_ends = N.simulate(pools, seed, depth, reach)
        names = [n for n, _, _ in placed]
        stats = []
        for lv in LEVELS:
            rooms = [n for n in names if n.startswith('b%d/' % lv) and not any(t in n for t in ('main', 'corridor', 'corner', 'tee', '_end', 'approach'))]
            stats.append('B%d %d oda/%d tip' % (lv, len(rooms), len(set(r[:-2] if r.endswith('_b') else r for r in rooms))))
        xs = [b[0] for _, b, q in placed] + [b[0] + q[0] for _, b, q in placed]
        zs = [b[2] for _, b, q in placed] + [b[2] + q[2] for _, b, q in placed]
        ys = [b[1] for _, b, q in placed]
        plans.append(sorted((n, b) for n, b, q in placed))
        print('seed %d parca %3d  %s  arena %s yaklasim %s  cokme %d  kutu %dx%d derinlik %d  kapanmayan uc %d' % (
            seed, len(placed), ', '.join(stats), 'arena' in names, 'b2/approach' in names, sum('collapse' in n for n in names), max(xs) - min(xs), max(zs) - min(zs), -min(ys), open_ends))
    shared = [len(set(plans[0]) & set(a)) for a in plans[1:]]
    print('plan karsilastirma: seed 1 ile ortak (parca+konum) %s / %s' % (shared, [len(a) for a in plans[1:]]))
    return plans


def build():
    import shutil
    for sub in ('structure', 'worldgen/template_pool'):
        shutil.rmtree(os.path.join(N.DATA, sub, 'blacksite'), ignore_errors=True)
    for level in LEVELS:
        build_level(level)
    for k, seed in enumerate((2301, 2302)):
        name = 'pod_hall' + ('_b' if k else '')
        pods(seed=seed, name='b2/' + name)
        HALLS[2].append((name, 2 if not k else 1))
    approach()
    arena(name='arena')
    hub()
    yard()
    pools = write_pools()
    print('pieces', len([n for n in N.PIECES if not n.startswith('sample')]))
    report(pools, 6, 100)
    return pools


if __name__ == '__main__':
    build()
