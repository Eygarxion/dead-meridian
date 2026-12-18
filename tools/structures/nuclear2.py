import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'audit'))
import arch
from arch import Grid, Site
import random
import shutil
from kit import DATA, HORIZ, OPP, PREV, SITTING, STEP, VEHICLE_SIZES, Struct, full

arch.TALL |= {'weapon_rack', 'specimen_tank', 'specimen_tank_broken'}
ROOT = 'nuclear/'
NS = 'deadmeridian:'
MAIN, CORR, DOOR, GATE, SHAFT, BOSS = (NS + 'nuclear_' + k for k in ('main', 'corridor', 'door', 'gate', 'shaft', 'boss'))
ENTRY = NS + 'nuclear_entry'
LOOT = NS + 'chests/nuclear_facility'
RARE = NS + 'chests/nuclear_rare'
FILE = NS + 'chests/classified'
QUARTERS, MEDICAL, STORAGE, LABS = (NS + 'chests/nuclear_' + k for k in ('quarters', 'medical', 'storage', 'lab'))
M = 'deadmeridian:'
PAL = {
    1: dict(back='stone', wall='light_gray_concrete', base='gray_concrete', stripe='yellow_concrete', cap='smooth_stone', ceil='white_concrete',
            floor='light_gray_concrete', lane='gray_concrete', trim='black_concrete', glass='glass_pane', door='waxed_copper_door', sign='level_sign_1'),
    2: dict(back='stone', wall='polished_andesite', base=M + 'metal_panel', stripe='orange_concrete', cap='polished_andesite', ceil='smooth_stone',
            floor='polished_andesite', lane='andesite', trim='orange_terracotta', glass='glass_pane', door='waxed_exposed_copper_door', sign='level_sign_2'),
    3: dict(back='deepslate', wall='deepslate_tiles', base='black_concrete', stripe='lime_concrete', cap='polished_deepslate', ceil='polished_deepslate',
            floor='polished_blackstone', lane='polished_deepslate', trim='black_concrete', glass='lime_stained_glass_pane', door='waxed_weathered_copper_door',
            sign='level_sign_3'),
}
WIDTH = {MAIN: 7, CORR: 5, DOOR: 3, GATE: 5, BOSS: 5}
HEIGHT = {MAIN: 6, CORR: 5, DOOR: 3, GATE: 4, BOSS: 6}
PIECES = {}


def pool(key):
    return NS + ROOT + key


def shell(w, d, ch='.'):
    g = Grid(w, d, ch)
    g.h(0, 0, w - 1).h(d - 1, 0, w - 1).v(0, 0, d - 1).v(w - 1, 0, d - 1)
    return g


def parse(text):
    rows = [r for r in text.strip('\n').split('\n')]
    g = Grid(len(rows[0]), len(rows))
    for r, row in enumerate(rows):
        if len(row) != g.w:
            raise ValueError('row %d width %d != %d' % (r, len(row), g.w))
        g.rows[r] = list(row)
    return g


class Piece(Site):
    def __init__(self, name, sx, sy, sz, level, seed):
        super().__init__(ROOT + name, sx, sy, sz, seed)
        self.name, self.level, self.pal = name, level, PAL[level]
        self.jigs = []
        self.loot = LOOT
        self.fill(0, 0, 0, sx - 1, sy - 1, sz - 1, self.pal['back'])

    def wall_block(self, dy, h, rib):
        pal = self.pal
        if self.level == 1:
            return pal['base'] if dy == 1 else pal['stripe'] if dy == 2 else pal['cap'] if dy == h - 1 else pal['wall']
        if self.level == 2:
            if rib:
                return M + 'rusted_panel'
            return pal['base'] if dy == 1 else pal['stripe'] if dy == 3 else pal['wall']
        if dy in (2, h - 2):
            return pal['stripe']
        if dy == 1:
            return pal['base']
        if rib:
            return pal['cap']
        return 'cracked_deepslate_tiles' if self.chance(0.12) else pal['wall']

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
        step = {1: 99, 2: 4, 3: 3}[self.level]
        for r, row in enumerate(g.rows):
            for c, ch in enumerate(row):
                if ch == '#':
                    rib = (c + r) % step == 0 and (c in (0, g.w - 1) or r in (0, g.d - 1))
                    for dy in range(1, h):
                        self.set(x0 + c, y + dy, z0 + r, self.wall_block(dy, h, rib))
        return rooms

    def room_at(self, x, z, y=0):
        for room in self.rooms:
            if room.y == y and (x, z) in room.cells:
                return room
        return None

    def gate(self, x, z, facing, kind, target, y=0, priority=0, frame=True, jig=True):
        dx, dz = STEP[facing]
        px, pz = (1, 0) if dz else (0, 1)
        half, height = WIDTH[kind] // 2, HEIGHT[kind]
        for k in range(-half, half + 1):
            cx, cz = x + px * k, z + pz * k
            for dy in range(1, height + 1):
                self.blocks.pop((cx, y + dy, cz), None)
                self.keep.add((cx, y + dy, cz))
            for depth in (0, 1, 2):
                self.no_furniture.add((cx - dx * depth, cz - dz * depth))
            room = self.room_at(cx - dx, cz - dz, y)
            if room:
                room.doors += 1
                room.clear |= {(cx - dx, cz - dz), (cx - 2 * dx, cz - 2 * dz)} & room.cells
        if frame and kind in (DOOR, GATE, BOSS):
            for k in (-half - 1, half + 1):
                for dy in range(1, height + 2):
                    self.set(x + px * k, y + dy, z + pz * k, self.pal['trim'])
            for k in range(-half, half + 1):
                self.set(x + px * k, y + height + 1, z + pz * k, self.pal['trim'])
        if jig:
            self.jigs.append((x, y + 1, z, facing, kind, target, priority))
        if self.entry is None:
            self.entry = (x - dx, y + 1, z - dz)

    def vertical(self, x, y, z, front, target, priority=0):
        self.jigs.append((x, y, z, front, SHAFT, target, priority))

    def add(self, room, name, x, z, facing='north', dy=1, **props):
        cells = [(x, z)]
        if name in SITTING:
            bx, bz = STEP[OPP[facing]]
            if not (full(self.get(x + bx, room.y + 1, z + bz)) and full(self.get(x + bx, room.y + 2, z + bz))):
                return self.body(room, [name], wall=True)
        if name in ('bunk_bed', 'stretcher', 'military_cot'):
            sx, sz = STEP[facing]
            cells.append((x + sx, z + sz))
        if dy == 1 and not self.fits(room, cells):
            return False
        if len(cells) == 2:
            self.cot(name, x, room.y + 1, z, facing)
            self.keep |= {(c[0], room.y + 1, c[1]) for c in cells}
        else:
            self.item(room, name, x, z, facing, dy=dy, **props)
        return True

    def desk(self, room, x, z, facing, top='computer_monitor', chair='office_chair', table='metal_table'):
        dx, dz = STEP[facing]
        if not self.fits(room, [(x, z), (x + dx, z + dz)]):
            return False
        self.item(room, table, x, z)
        if top:
            self.item(room, top, x, z, facing, dy=2, **({'lit': 'true' if self.chance(0.3) else 'false'} if top == 'computer_monitor' else {}))
        if chair:
            self.item(room, chair, x + dx, z + dz, OPP[facing])
        return True

    def wall_items(self, room, y, names, rate=1.0, height=3, limit=99):
        placed = 0
        for x, z, f in self.ring(room, solid_back=True):
            if placed >= limit or not names:
                break
            if self.chance(rate) and self.mount(names[placed % len(names)], x, y + height, z, f):
                placed += 1
        return placed

    def lamps(self, y, h, cells, step=5, kind=None):
        for x, z in sorted(cells):
            if x % step == step // 2 and z % step == step // 2 and self.get(x, y + h - 1, z) is None and full(self.get(x, y + h, z)):
                if kind:
                    self.mod(kind, x, y + h - 1, z, 'north')
                else:
                    self.lamp(x, y + h - 1, z, flicker=self.chance({1: 0.2, 2: 0.45, 3: 0.7}[self.level]))

    def pipe_run(self, y, a, b, joints=True):
        (x0, z0), (x1, z1) = a, b
        axis = 'x' if z0 == z1 else 'z'
        cells = [(x, z0) for x in range(min(x0, x1), max(x0, x1) + 1)] if axis == 'x' else [(x0, z) for z in range(min(z0, z1), max(z0, z1) + 1)]
        for i, (x, z) in enumerate(cells):
            if self.get(x, y, z) is None:
                if joints and i % 6 == 3:
                    self.mod('pipe_joint', x, y, z, 'north')
                else:
                    self.set(x, y, z, M + 'industrial_pipe', axis=axis)
                self.keep.add((x, y, z))

    def litter(self, room, count, items=arch.LITTER):
        cells = sorted(room.cells)
        for _ in range(count):
            x, z = self.R.choice(cells)
            if not self.taken(room, x, z) and full(self.get(x, room.y, z)) and (x, z) not in self.no_furniture:
                self.mod(self.R.choice(items), x, room.y + 1, z, self.R.choice(HORIZ))

    def body(self, room, names, wall=False):
        name = self.R.choice(names)
        if wall or name in SITTING:
            seats = self.ring(room, solid_back=True)
            self.R.shuffle(seats)
            for x, z, f in seats:
                if self.get(x, room.y + 2, z) is None and self.fits(room, [(x, z)]):
                    self.item(room, name, x, z, f)
                    return True
            return False
        cells = sorted(room.cells)
        for _ in range(12):
            x, z = self.R.choice(cells)
            if self.fits(room, [(x, z), (x, z - 1)]):
                self.item(room, name, x, z, 'north')
                return True
        return False

    def rubble(self, room, cx, cz, r, height=2):
        for x, z in sorted(room.cells):
            d = max(abs(x - cx), abs(z - cz))
            if d <= r and (x, z) not in self.no_furniture and not self.taken(room, x, z):
                top = max(0, height - d + self.R.randint(-1, 0))
                for dy in range(1, top + 1):
                    self.set(x, room.y + dy, z, self.R.choice(['cobblestone', 'gravel', 'tuff', 'cobbled_deepslate'] if dy < top else
                                                              ['cobblestone_slab', 'cobbled_deepslate_slab', 'tuff_slab']),
                             **({'type': 'bottom', 'waterlogged': 'false'} if dy == top else {}))
                if top == 0 and self.chance(0.5):
                    self.mod('debris', x, room.y + 1, z, self.R.choice(HORIZ))

    def seal(self):
        for x, y, z, front, kind, target, priority in self.jigs:
            top = 'south' if front in ('up', 'down') else 'up'
            final = 'minecraft:air' if kind not in (SHAFT, ENTRY) else 'minecraft:' + (self.pal['back'] if kind == SHAFT else self.pal['floor'])
            self.nbt[(x, y, z)] = {'id': 'minecraft:jigsaw', 'name': kind, 'target': kind, 'pool': target or 'minecraft:empty',
                                   'joint': 'aligned' if kind == SHAFT else 'rollable', 'final_state': final, 'selection_priority': priority,
                                   'placement_priority': priority}
            if kind in WIDTH and target:
                px, pz = (1, 0) if front in ('north', 'south') else (0, 1)
                column = []
                for dy in range(HEIGHT[kind]):
                    name = None
                    for side in (WIDTH[kind] // 2 + 2, -(WIDTH[kind] // 2 + 2), WIDTH[kind] // 2 + 1, -(WIDTH[kind] // 2 + 1)):
                        b = self.get(x + px * side, y + dy, z + pz * side)
                        if b and full(b):
                            name = b
                            break
                    name = name or self.pal['wall']
                    column.append(name if ':' in name else 'minecraft:' + name)
                self.nbt[(x, y, z)]['seal'] = column
            self.set(x, y, z, 'jigsaw', orientation=front + '_' + top)

    def deliver(self, preview=False):
        self.validate(verbose=False)
        self.finish(verbose=False)
        report = self.check() if self.entry else {'rooms': len(self.rooms), 'bad': []}
        if preview:
            os.makedirs(PREV, exist_ok=True)
            cut = Struct(*self.size)
            cut.blocks = {k: v for k, v in self.blocks.items() if k[1] <= min(preview, 4)}
            cut.render(os.path.join(PREV, 'n2_%s.png' % self.name.replace('/', '_')), yaw=-20, pitch=66, scale=max(6, min(34, 760 // max(self.size[0], self.size[2]))),
                       size=(1400, 1000))
        sx, sy, sz = self.size
        for x in range(sx):
            for y in range(sy):
                for z in range(sz):
                    if (x, y, z) not in self.blocks:
                        self.blocks[(x, y, z)] = ('air', {})
        self.seal()
        Struct.save(self, os.path.join(DATA, 'structure', self.path + '.nbt'))
        PIECES[self.name] = self
        bad = report.get('bad') or []
        print('%-26s %3dx%2dx%3d rooms %2d bad %d conn %s decor %s' % (self.name, sx, sy, sz, report.get('rooms', 0), len(bad), report.get('connections', '-'),
                                                                       report.get('decor', '-')), bad if bad else '')
        return report


def lane(p, y, cells, axis, mid):
    for x, z in cells:
        k = x if axis == 'z' else z
        if abs(k - mid) <= (1 if p.level != 2 else 0):
            p.set(x, y, z, p.pal['lane'] if p.level != 2 else M + 'metal_grate')
        elif p.level == 3 and abs(k - mid) == 2:
            p.set(x, y, z, 'lime_concrete' if (x + z) % 4 else 'black_concrete')


def corridor(level, name, main=False, variant=0, seed=1):
    kind = MAIN if main else CORR
    w, h, length = WIDTH[kind] + 2, HEIGHT[kind] + 1, 21
    p = Piece('l%d/%s' % (level, name), w, h + 1, length, level, seed)
    g = shell(w, length)
    p.plan(0, h, 0, 0, g)
    inner = [(x, z) for x in range(1, w - 1) for z in range(1, length - 1)]
    lane(p, 0, [(x, z) for x in range(1, w - 1) for z in range(0, length)], 'z', w // 2)
    lv = 'l%d/' % level
    ends = pool(lv + ('main' if main else 'corridors'))
    p.gate(w // 2, 0, 'north', kind, ends, frame=False)
    p.gate(w // 2, length - 1, 'south', kind, ends, frame=False)
    if main:
        sides = {0: [(10, 'west', DOOR, 'rooms'), (10, 'east', GATE, 'halls')],
                 1: [(10, 'west', GATE, 'halls'), (10, 'east', CORR, 'corridors')],
                 2: [(10, 'west', CORR, 'corridors'), (10, 'east', DOOR, 'rooms')]}[variant]
    else:
        sides = {0: [(10, 'west', DOOR, 'rooms'), (10, 'east', DOOR, 'rooms')], 1: [(10, 'west', DOOR, 'rooms'), (10, 'east', DOOR, 'rooms')],
                 2: [(10, 'east', DOOR, 'rooms'), (10, 'west', GATE, 'halls')], 3: [(10, 'west', DOOR, 'rooms'), (10, 'east', DOOR, 'rooms')]}[variant]
    for z, side, k, target in sides:
        p.gate(0 if side == 'west' else w - 1, z, side, k, pool(lv + target))
    dress_corridor(p, h, w, length, inner, variant, main)
    return p.deliver()


def dress_corridor(p, h, w, length, inner, variant, main):
    level = p.level
    if level == 1:
        p.lamps(0, h, inner, step=4 if not main else 5)
        for z in range(3, length - 3, 7):
            if p.chance(0.5):
                p.mount('poster_evacuate' if p.chance(0.5) else p.pal['sign'], 1, 3, z, 'east')
        if main and p.chance(0.7):
            p.mount('security_camera', w - 2, h - 1, 2, 'west')
    elif level == 2:
        p.pipe_run(h - 1, (1, 1), (1, length - 2))
        if main:
            p.pipe_run(h - 2, (w - 2, 1), (w - 2, length - 2))
        for z in range(2, length - 2, 6):
            side = (z // 6) % 2
            x, f = (1, 'east') if side else (w - 2, 'west')
            if not p.mount('wall_light' if p.chance(0.6) else 'emergency_lamp', x, 4, z, f):
                p.mount('emergency_lamp', w - 1 - x, 4, z + 1, OPP[f])
        for z in range(4, length - 4, 5):
            if p.chance(0.35):
                p.set(w // 2 + p.R.choice([-1, 1]), h, z, M + 'vent_duct')
    else:
        for z in range(2, length - 2, 5):
            x, f = (1, 'east') if (z // 5) % 2 else (w - 2, 'west')
            p.mount('emergency_lamp', x, 4, z, f)
        for z in range(3, length - 3, 4):
            if p.chance(0.4):
                x = p.R.randint(1, w - 2)
                for dy in range(1, p.R.randint(2, 3)):
                    if p.get(x, h - dy, z) is None:
                        p.set(x, h - dy, z, 'chain', axis='y', waterlogged='false')
        p.lamps(0, h, inner, step=7)
    free = [(x, z) for x, z in inner if (x, z) not in p.no_furniture and x in (1, w - 2)]
    p.R.shuffle(free)
    extras = {1: ['trash_bin', 'vending_machine', 'filing_cabinet', 'scattered_papers', 'backpack'],
              2: ['oil_drum', 'hazard_barrel', 'jerry_can', 'debris', 'ammo_crate', 'generator'],
              3: ['waste_drum', 'hazard_barrel', 'debris', 'body_bag', 'broken_glass', 'blood_pool']}[level]
    count = {0: 2, 1: 4, 2: 3, 3: 2}.get(variant, 2) + (2 if main else 0)
    for x, z in free[:count]:
        name = p.R.choice(extras)
        if p.get(x, 1, z) is None and (name != 'vending_machine' or p.get(x, 2, z) is None):
            f = 'east' if x == 1 else 'west'
            if name == 'vending_machine':
                p.tall(name, x, 1, z, f)
            else:
                p.mod(name, x, 1, z, f)
            p.no_furniture.add((x, z))
    if variant == 1 and not main:
        z = length // 2 + 3
        for x in range(1, w - 1):
            if x != w // 2 + 1:
                p.mod('concrete_barrier' if level < 3 else 'sandbag', x, 1, z, 'north')
        p.mod('corpse_soldier' if level < 3 else 'corpse_irradiated', w // 2, 1, z + 2, 'east')
        p.blood(w // 2 - 1, 1, z + 2)
    if level == 3 or variant == 2:
        for _ in range(3):
            x, z = p.R.choice(inner)
            if p.get(x, 1, z) is None and (x, z) not in p.no_furniture:
                p.blood(x, 1, z)


def node(level, name, exits, main=False, seed=1):
    kind = MAIN if main else CORR
    w, h = WIDTH[kind] + 2, HEIGHT[kind] + 1
    p = Piece('l%d/%s' % (level, name), w, h + 1, w, level, seed)
    p.plan(0, h, 0, 0, shell(w, w))
    c = w // 2
    lane(p, 0, [(x, z) for x in range(1, w - 1) for z in range(0, w)], 'z', c)
    lv = 'l%d/' % level
    spots = {'north': (c, 0), 'south': (c, w - 1), 'west': (0, c), 'east': (w - 1, c)}
    for facing, k in exits:
        target = pool(lv + ('main' if k == MAIN else 'corridors'))
        p.gate(*spots[facing], facing, k, target, frame=False)
    p.lamps(0, h, [(c, c)], step=1)
    if level > 1:
        p.mount('emergency_lamp', 1, 4, 1, 'east')
    p.mount(p.pal['sign'], w - 2, 3, 1, 'south')
    return p.deliver()


def plug(level, name, kind, seed=1):
    w, h = WIDTH[kind] + 2, HEIGHT[kind] + 1
    p = Piece('l%d/%s' % (level, name), w, h + 1, 1, level, seed)
    for x in range(w):
        for dy in range(1, h):
            p.set(x, dy, 0, p.wall_block(dy, h, False))
        p.set(x, 0, 0, p.pal['floor'])
    p.jigs.append((w // 2, 1, 0, 'north', kind, None, 0))
    sx, sy, sz = p.size
    p.seal()
    final = p.wall_block(1, h, False)
    p.nbt[(w // 2, 1, 0)]['final_state'] = final if ':' in final else 'minecraft:' + final
    Struct.save(p, os.path.join(DATA, 'structure', p.path + '.nbt'))
    PIECES[p.name] = p


def room(level, name, w, d, h, fill, kind=DOOR, text=None, door_x=None, seed=1, floor=None, floors=None, preview=False, loot=None, wreck=0.0):
    p = Piece('l%d/%s' % (level, name), w, h + 1, d, level, seed)
    p.loot = loot or LOOT
    g = parse(text) if text else shell(w, d, 'r')
    rooms = p.plan(0, h, 0, 0, g, floor=floor, floors=floors)
    dx = door_x if door_x is not None else w // 2
    p.gate(dx, 0, 'north', kind, None)
    fill(p, {r.kind: r for r in rooms}, rooms)
    if wreck:
        ruin(p, rooms, wreck)
    return p.deliver(preview=h if preview else False)


def ruin(p, rooms, amount):
    for r in rooms:
        if len(r.cells) < 12:
            continue
        cells = sorted(r.cells)
        for _ in range(1 + int(amount * 2)):
            x, z = p.R.choice(cells)
            p.rubble(r, x, z, p.R.randint(1, 2), 2)
        p.litter(r, int(3 + 6 * amount), ['debris', 'broken_glass', 'blood_pool', 'scattered_papers', 'debris'])
        for x, z in cells:
            y = r.y + r.h - 1
            if p.short(x, y, z) in ('ceiling_lamp', 'flickering_lamp') and p.chance(amount):
                p.blocks.pop((x, y, z), None)
                if p.chance(0.5):
                    p.set(x, r.y + r.h, z, 'cobbled_deepslate' if p.level == 3 else 'cobblestone')


def c_infirmary(p, r):
    x0, z0, x1, z1 = p.bounds(r)
    for x in range(x0 + 1, x1, 3):
        if p.add(r, 'stretcher', x, z1 - 1, 'south'):
            p.add(r, 'iv_stand', x + 1, z1, 'north')
    p.wall_run(r, ['filing_cabinet', None, 'locker', None, None, 'kitchen_sink', None, None], rate=0.7, limit=4)
    p.desk(r, x0 + 1, z0, 'south')
    p.add(r, 'wheelchair', x1 - 1, z0 + 1, 'west')
    p.chest(x1, r.y + 1, z0, 'west', MEDICAL) if not p.taken(r, x1, z0) and (x1, z0) not in p.no_furniture else None
    p.lights(r, step=4)
    p.litter(r, 3, ['blood_pool', 'scattered_papers', 'broken_glass'])
    p.body(r, ['corpse_patient', 'corpse_doctor', 'body_bag'])


def c_lockers(p, r):
    x0, z0, x1, z1 = p.bounds(r)
    p.wall_run(r, ['locker', 'locker', 'locker', None], rate=0.9, limit=14)
    for z in range(z0 + 2, z1 - 1, 3):
        for x in range(x0 + 2, x1 - 1):
            if x % 4:
                p.add(r, 'metal_bench', x, z, 'north')
    p.add(r, 'backpack', x0 + 2, z0 + 1, 'south')
    p.lights(r, step=4)
    p.litter(r, 2)


def c_depot(p, r):
    x0, z0, x1, z1 = p.bounds(r)
    for x in range(x0 + 2, x1 - 1, 3):
        for z in range(z0 + 2, z1 - 1):
            if p.get(x, r.y + 2, z) is None and p.chance(0.85):
                p.add(r, 'store_shelf', x, z, 'east' if (x - x0) % 6 < 3 else 'west')
    for x, z, f in p.ring(r, solid_back=True):
        if p.chance(0.22):
            p.add(r, p.R.choice(['oil_drum', 'ammo_crate', 'hazard_barrel', 'jerry_can', 'generator', 'locker']), x, z, f)
    cx, cz = x1, z1
    if p.fits(r, [(cx, cz)]):
        p.chest(cx, r.y + 1, cz, 'north', STORAGE)
    p.wall_items(r, r.y, ['wall_light', 'emergency_lamp'], rate=0.1, limit=3, height=4)
    p.lamps(r.y, r.h, r.cells, step=6)
    p.litter(r, 3, ['debris', 'scattered_papers'])


def c_prep(p, r):
    x0, z0, x1, z1 = p.bounds(r)
    p.wall_run(r, ['locker', 'locker', None, 'hazard_barrel', None, 'locker', None, 'filing_cabinet'], rate=0.85, limit=9)
    for x in range(x0 + 2, x1 - 1, 2):
        p.add(r, 'metal_bench', x, (z0 + z1) // 2, 'north')
    for x, z in sorted(r.cells):
        if (x - x0) % 3 == 1 and z == z0 + 1:
            p.set(x, r.y, z, M + 'metal_grate')
            if p.get(x, r.y + r.h - 1, z) is None:
                p.set(x, r.y + r.h - 1, z, 'iron_bars')
    p.wall_items(r, r.y, ['radiation_sign', 'wall_light', 'biohazard_sign'], rate=0.12, limit=4)
    p.lamps(r.y, r.h, r.cells, step=6)
    p.body(r, ['corpse_hazmat', 'corpse_irradiated'])


def c_pipes(p, r):
    x0, z0, x1, z1 = p.bounds(r)
    for i, z in enumerate(range(z0 + 1, z1, 3)):
        y = r.y + 2 + (i % 3)
        p.pipe_run(y, (x0, z), (x1, z))
        for x in range(x0 + 2, x1, 5):
            for dy in range(r.y + 1, y):
                if p.get(x, dy, z) is None:
                    p.set(x, dy, z, M + 'industrial_pipe', axis='y')
            p.no_furniture.add((x, z))
    for x, z, f in p.ring(r, solid_back=True):
        if p.chance(0.15):
            p.add(r, p.R.choice(['generator', 'control_panel', 'broken_control_panel', 'oil_drum']), x, z, f)
    for x, z in sorted(r.cells):
        if (x + z) % 9 == 0:
            p.set(x, r.y + r.h, z, M + 'vent_duct')
    p.wall_items(r, r.y, ['emergency_lamp', 'wall_light'], rate=0.12, limit=4, height=4)
    p.litter(r, 3, ['debris', 'blood_pool'])


def c_control(p, r):
    x0, z0, x1, z1 = p.bounds(r)
    for x in range(x0 + 1, x1):
        if x % 5 != 2:
            if p.add(r, 'broken_control_panel' if p.chance(0.1 * p.level) else 'control_panel', x, z1, 'north') and p.chance(0.5):
                p.add(r, 'office_chair', x, z1 - 1, 'south')
    p.wall_run(r, ['server_rack', None, 'server_rack', None, 'filing_cabinet', None, None], rate=0.7, limit=5)
    p.add(r, 'map_table', (x0 + x1) // 2, (z0 + z1) // 2, 'north')
    p.wall_items(r, r.y, ['security_camera', p.pal['sign'], 'radiation_sign'], rate=0.1, limit=3)
    p.lamps(r.y, r.h, r.cells, step=5)
    p.litter(r, 3)
    p.body(r, ['corpse_scientist', 'corpse_soldier'])


def c_containment(p, r):
    x0, z0, x1, z1 = p.bounds(r)
    for x in range(x0 + 2, x1 - 1, 3):
        for z in range(z0 + 3, z1 - 1, 3):
            if p.get(x, r.y + 2, z) is None and p.fits(r, [(x, z)]):
                p.item(r, 'specimen_tank_broken' if p.chance(0.35) else 'specimen_tank', x, z, 'north')
                p.set(x, r.y, z, 'lime_stained_glass' if p.chance(0.5) else M + 'reactor_casing')
    p.wall_run(r, ['fuel_rod_rack', None, 'lab_bench', None, 'locker', None, 'hazard_barrel', None], rate=0.75, limit=7)
    if p.fits(r, [(x1, z0)]):
        p.chest(x1, r.y + 1, z0, 'west', LABS)
    p.wall_items(r, r.y, ['emergency_lamp', 'biohazard_sign', 'emergency_lamp', 'radiation_sign'], rate=0.18, limit=6, height=4)
    p.lamps(r.y, r.h, r.cells, step=8)
    p.litter(r, 5, ['broken_glass', 'blood_pool', 'blood_splatter', 'debris'])
    p.body(r, ['corpse_scientist', 'corpse_irradiated', 'corpse_doctor'])


def c_cell(p, r):
    x0, z0, x1, z1 = p.bounds(r)
    p.add(r, 'stretcher', x0, z1 - 1, 'south') if p.chance(0.7) else p.add(r, 'steel_toilet', x0, z1, 'north')
    p.add(r, p.R.choice(['corpse_patient', 'body_bag', 'corpse_irradiated', 'iv_stand']), x1, z1, 'north')
    if p.chance(0.5):
        p.blood((x0 + x1) // 2, r.y + 1, (z0 + z1) // 2)
    p.set((x0 + x1) // 2, r.y + r.h, (z0 + z1) // 2, 'verdant_froglight')


def c_vault(p, r):
    x0, z0, x1, z1 = p.bounds(r)
    for x, z, f in p.ring(r, solid_back=True):
        if p.chance(0.4):
            p.add(r, p.R.choice(['ammo_crate', 'hazard_barrel', 'waste_drum', 'weapon_rack', 'locker']), x, z, f)
    for x in range(x0, x1 + 1):
        p.set(x, r.y, (z0 + z1) // 2, 'yellow_concrete' if x % 2 else 'black_concrete')
    for x, loot in ((x0 + 1, RARE), (x1 - 1, RARE)):
        if p.fits(r, [(x, z1)]):
            p.chest(x, r.y + 1, z1, 'north', loot)
    p.wall_items(r, r.y, ['emergency_lamp', 'blood_writing_do_not_open', 'emergency_lamp'], rate=0.2, limit=3)
    p.body(r, ['corpse_soldier_sitting', 'corpse_soldier'])
    p.lamps(r.y, r.h, r.cells, step=6)


def c_rubble(p, r):
    x0, z0, x1, z1 = p.bounds(r)
    p.rubble(r, x1 - 2, z1 - 2, 4, 4)
    p.rubble(r, x0 + 1, z1 - 1, 2, 3)
    for x in range(x0, x1 + 1):
        for z in range(z1 - 4, z1 + 1):
            if p.chance(0.5):
                p.set(x, r.y + r.h, z, 'cobbled_deepslate' if p.level == 3 else 'cobblestone')
    p.add(r, 'waste_drum', x0, z0, 'east')
    p.body(r, ['corpse_rubble', 'corpse_legless'])
    p.wall_items(r, r.y, ['emergency_lamp'], rate=0.1, limit=2, height=4)
    p.litter(r, 6, ['debris', 'broken_glass', 'debris'])


def c_briefing(p, r):
    x0, z0, x1, z1 = p.bounds(r)
    for z in range(z0 + 4, z1 - 3, 2):
        for x in range(x0 + 3, x1 - 2):
            if x != (x0 + x1) // 2 and p.chance(0.85):
                p.add(r, 'metal_chair', x, z, 'south')
    for x in range((x0 + x1) // 2 - 2, (x0 + x1) // 2 + 3):
        p.add(r, 'metal_table', x, z1 - 2)
    p.mount('chalkboard', (x0 + x1) // 2, r.y + 2, z1, 'north')
    p.wall_items(r, r.y, ['poster_evacuate', p.pal['sign'], 'security_camera', 'poster_helcar'], rate=0.06, limit=4)
    p.wall_run(r, ['filing_cabinet', None, None, None, None, 'trash_bin', None, None, None, None], rate=0.6, limit=4)
    p.lights(r, step=5)
    p.litter(r, 6)
    p.body(r, ['corpse_soldier', 'corpse_bitten'])


CUSTOM = {'i': c_infirmary, 'n': c_lockers, 'E': c_depot, 'h': c_prep, 'P': c_pipes, 'T': c_control, 'X': c_containment, 'z': c_cell, 'Z': c_cell,
          'V': c_vault, 'r': c_rubble, 'b': c_briefing}


def std(p, rooms, skip=''):
    for r in rooms:
        if r.kind in skip:
            continue
        if r.kind in CUSTOM:
            CUSTOM[r.kind](p, r)
        else:
            arch.furnish(p, r)


def auto(p, R, rooms):
    std(p, rooms)


def box(w, d, ch):
    return '\n'.join(['#' * w] + ['#' + ch * (w - 2) + '#'] * (d - 2) + ['#' * w])


def split(w, d, left, right, at, door_z, doors=((1, 'D'),)):
    rows = ['#' * w]
    for z in range(1, d - 1):
        rows.append('#' + left * (at - 1) + ('D' if z == door_z else '#') + right * (w - at - 2) + '#')
    rows.append('#' * w)
    return '\n'.join(rows)


def mirror(text):
    return '\n'.join(row[::-1] for row in text.split('\n'))


CATALOG = {
    1: [('archive', split(19, 13, 'o', 'a', 10, 6), 5, QUARTERS, {'o': 'light_gray_wool'}), ('infirmary', split(19, 13, 'i', 's', 12, 4), 6, MEDICAL, {'i': 'white_concrete'}),
        ('lockers', split(17, 13, 'n', 'w', 11, 8), 5, QUARTERS, {}), ('lounge', split(19, 13, 'l', 'K', 12, 5), 6, QUARTERS, {'l': 'cyan_terracotta'}),
        ('storage', box(13, 15, 'E'), None, STORAGE, {}), ('server', split(17, 13, 'v', 'x', 10, 6), 5, LOOT, {}), ('meeting', box(15, 11, 'm'), None, QUARTERS, {'m': 'gray_wool'}),
        ('control_room', box(15, 13, 'T'), None, LOOT, {})],
    2: [('depot', box(17, 17, 'E'), None, STORAGE, {}), ('prep_room', box(15, 11, 'h'), None, LABS, {}), ('pipe_gallery', box(19, 13, 'P'), None, STORAGE, {}),
        ('control_room', box(15, 13, 'T'), None, LOOT, {}), ('maintenance', split(19, 13, 'x', 'E', 10, 6), 5, STORAGE, {}),
        ('staff_room', split(17, 11, 'n', 'l', 9, 5), 4, QUARTERS, {})],
    3: [('containment', box(17, 15, 'X'), None, LABS, {}), ('control_cabin', box(13, 11, 'T'), None, LOOT, {}), ('vault', box(13, 13, 'V'), None, RARE, {}),
        ('collapsed', box(15, 13, 'r'), None, LOOT, {}), ('cell_block', '\n'.join(['#' * 19] + ['#' + 'u' * 17 + '#'] * 4 + ['##D###D###D###D####'] + ['#zzz#ZZZ#zzz#ZZZ###'] * 4 + ['#' * 19]), 9, MEDICAL, {}),
        ('high_risk_lab', split(21, 13, 'X', 'T', 13, 6), 6, LABS, {})],
}
CUSTOM['u'] = lambda p, r: (p.wall_run(r, ['locker', None, None, 'filing_cabinet', None, None, None], rate=0.6, limit=3), p.desk(r, p.bounds(r)[0] + 2, p.bounds(r)[1], 'south'),
                            p.wall_items(r, r.y, ['emergency_lamp', 'biohazard_sign'], rate=0.15, limit=3, height=4), p.litter(r, 4, ['blood_pool', 'broken_glass', 'debris']),
                            p.lamps(r.y, r.h, r.cells, step=7))
ROOMS = {1: [], 2: [], 3: []}
HALLS = {1: [], 2: [], 3: []}


def catalog(level):
    for k, (name, text, door_x, loot, floors) in enumerate(CATALOG[level]):
        w, d = len(text.split('\n')[0]), len(text.split('\n'))
        for v, (suffix, damage) in enumerate((('', {1: 0.0, 2: 0.15, 3: 0.35}[level]), ('_b', {1: 0.25, 2: 0.45, 3: 0.7}[level]))):
            plan = mirror(text) if v else text
            dx = door_x if door_x is not None else w // 2
            room(level, name + suffix, w, d, 7 if level < 3 else 8, auto, text=plan, door_x=w - 1 - dx if v else dx, seed=level * 1000 + k * 10 + v, floors=floors,
                 loot=loot, wreck=damage)
            ROOMS[level].append((name + suffix, 2 if not v else 1))


def f_control(p, R, rooms):
    r = R['r']
    for z in (5, 8, 11):
        for x in list(range(3, 11)) + list(range(14, 22)):
            if x % 4 == 2:
                continue
            panel = 'broken_control_panel' if p.chance(0.12) else 'control_panel'
            if p.fits(r, [(x, z), (x, z - 1)]):
                p.item(r, panel, x, z, 'north')
                if p.chance(0.7):
                    p.item(r, 'office_chair', x, z - 1, 'south')
    for x in range(10, 16):
        for dy in range(2, 7):
            lit = (x * 7 + dy * 3) % 5
            p.set(x, dy, 20, 'black_concrete' if lit > 1 else 'yellow_stained_glass' if lit else 'red_stained_glass')
        p.set(x, 7, 20, 'yellow_concrete')
    p.add(r, 'map_table', 12, 17, 'north')
    p.add(r, 'map_table', 13, 17, 'north')
    p.wall_items(r, 0, ['level_sign_1', 'security_camera', 'radiation_sign', 'poster_evacuate'], rate=0.06, limit=4)
    p.lights(r, step=5)
    p.litter(r, 6)
    p.body(r, ['corpse_soldier', 'corpse_scientist'])
    std(p, rooms, 'r')


def f_dorm(p, R, rooms):
    q = R['q']
    x0, z0, x1, z1 = p.bounds(q)
    for z in range(z0 + 1, z1, 3):
        for x, f in ((x0, 'east'), (x1, 'west')):
            if p.add(q, 'bunk_bed', x, z, f) and p.chance(0.8):
                p.add(q, 'locker', x, z - 1, f)
    p.add(q, 'metal_table', (x0 + x1) // 2, (z0 + z1) // 2)
    for dx, f in ((-1, 'east'), (1, 'west')):
        p.add(q, 'metal_chair', (x0 + x1) // 2 + dx, (z0 + z1) // 2, f)
    for _ in range(3):
        p.add(q, 'backpack', p.R.randint(x0 + 3, x1 - 3), p.R.randint(z0 + 1, z1 - 1), p.R.choice(HORIZ))
    p.lights(q, step=5)
    p.litter(q, 3)
    p.body(q, ['corpse_bitten', 'corpse_skeleton', 'body_bag'])
    std(p, rooms, 'q')


def f_mess(p, R, rooms):
    f = R['f']
    for z in (3, 7, 11):
        for x in range(3, 12):
            if x != 7:
                p.add(f, 'metal_table', x, z)
        for x in range(3, 12):
            if x != 7 and p.get(x, 1, z) == M + 'metal_table':
                for dz, face in ((-1, 'south'), (1, 'north')):
                    if p.chance(0.6):
                        p.add(f, 'metal_bench', x, z + dz, face)
    p.wall_run(f, ['vending_machine', None, None, 'trash_bin', None, None, None, None], rate=0.8, limit=4)
    p.lights(f, step=5)
    p.litter(f, 4)
    p.body(f, ['corpse_bitten', 'corpse_legless'])
    std(p, rooms, 'f')


def f_security(p, R, rooms):
    g = R['g']
    x0, z0, x1, z1 = p.bounds(g)
    for x in range(x0 + 1, x1, 2):
        p.desk(g, x, z1, 'north')
    p.wall_run(g, ['locker', 'filing_cabinet', None, 'radio_rack', None, None], rate=0.8, limit=4)
    p.wall_items(g, 0, ['security_camera', 'level_sign_1'], rate=0.1, limit=2)
    p.lights(g, step=4)
    p.litter(g, 2)
    u = R['U']
    for x, z, f in p.ring(u, solid_back=True):
        if p.get(x, 2, z) is None and p.chance(0.6):
            p.add(u, p.R.choice(['weapon_rack', 'ammo_crate', 'locker']), x, z, f)
    cx, cz = sorted(u.cells)[len(u.cells) // 2]
    if not p.taken(u, cx, cz):
        p.chest(cx, 1, cz, 'west', RARE)
    p.lights(u, step=3)
    std(p, rooms, 'gU')


TEXT = {}
TEXT['dorm'] = '\n'.join(['#' * 15] + ['#' + 'q' * 13 + '#'] * 10 + ['######D########', '#wwwwww#t#t#ss#', '#wwwwww#t#t#ss#', '#wwwwww#D#D#D##', '#' + 'w' * 13 + '#', '#' * 15])
TEXT['mess'] = '\n'.join(['#' * 21] + ['#' + 'f' * 13 + ('O' if z in (4, 5) else '#') + 'KKKKK#' for z in range(1, 10)] + ['#' + 'f' * 13 + '###D###'] +
                         ['#' + 'f' * 13 + ('D' if z == 12 else '#') + 'sssss#' for z in range(11, 14)] + ['#' * 21])
TEXT['security'] = '\n'.join(['#' * 13] + ['#ggggggg' + ('D' if z == 3 else '#') + 'jjj#' for z in range(1, 5)] + ['#ggggggg#####'] +
                             ['#ggggggg' + ('D' if z == 7 else '#') + 'UUU#' for z in range(6, 10)] + ['#' * 13])
TEXT['offices'] = '\n'.join(['#' * 19] + ['#' + 'o' * 10 + ('D' if z == 3 else '#') + 'mmmmmm#' for z in range(1, 7)] + ['#' + 'o' * 10 + '########'] +
                            ['#' + 'o' * 10 + ('D' if z == 10 else '#') + 'aaaaaa#' for z in range(8, 14)] + ['#' * 19])


def control_text():
    g = shell(25, 21, 'r')
    g.fill(1, 14, 8, 19, 'p').h(13, 1, 9, '+').v(9, 13, 19, '+').put('D', (9, 16))
    g.fill(17, 14, 23, 19, 'v').h(13, 16, 23).v(16, 13, 19).put('D', (16, 16))
    return g.text()


def level1(preview=False):
    for v in (0, 1, 2):
        corridor(1, 'main_%d' % v, True, v, seed=110 + v)
    for v in (0, 1, 2, 3):
        corridor(1, 'corridor_%d' % v, False, v, seed=120 + v)
    node(1, 'main_cross', [('north', MAIN), ('south', MAIN), ('west', CORR), ('east', CORR)], True, seed=130)
    node(1, 'corner', [('north', CORR), ('east', CORR)], seed=131)
    node(1, 'tee', [('north', CORR), ('east', CORR), ('west', CORR)], seed=132)
    for name, kind in (('main_end', MAIN), ('corridor_end', CORR), ('door_end', DOOR), ('gate_end', GATE)):
        plug(1, name, kind)
    room(1, 'control_hall', 25, 21, 9, f_control, GATE, control_text(), seed=141, preview=preview)
    room(1, 'dormitory', 15, 17, 7, f_dorm, text=TEXT['dorm'], seed=142, floors={'q': 'gray_wool'}, preview=preview)
    room(1, 'mess_hall', 21, 15, 7, f_mess, text=TEXT['mess'], door_x=7, seed=143, floors={'f': 'white_concrete', 'K': 'white_concrete'}, preview=preview)
    room(1, 'security', 13, 11, 7, f_security, text=TEXT['security'], door_x=4, seed=144, preview=preview)
    room(1, 'offices', 19, 15, 7, auto, text=TEXT['offices'], door_x=5, seed=145, floors={'o': 'light_gray_wool', 'm': 'cyan_terracotta'}, preview=preview, loot=QUARTERS)
    room(1, 'briefing_hall', 23, 17, 8, auto, GATE, box(23, 17, 'b'), seed=146, loot=QUARTERS)
    ROOMS[1] += [('dormitory', 2), ('mess_hall', 2), ('security', 2), ('offices', 2)]
    HALLS[1] += [('control_hall', 2), ('briefing_hall', 2)]
    catalog(1)


def catwalk(p, y, cells, rails=True):
    cells = set(cells)
    for x, z in cells:
        p.set(x, y, z, M + 'metal_grate')
        p.no_furniture.add((x, z))
    if rails:
        for x, z in cells:
            for dx, dz in STEP.values():
                n = (x + dx, z + dz)
                if n not in cells and p.get(n[0], y, n[1]) is None and p.get(n[0], y + 1, n[1]) is None and p.get(x, y + 1, z) is None:
                    p.set(x, y + 1, z, 'iron_bars')
                    break


def posts(p, y, spots, block='andesite_wall'):
    for x, z in spots:
        for dy in range(1, y):
            if p.get(x, dy, z) is None:
                p.set(x, dy, z, block)
        p.no_furniture.add((x, z))


def machine(p, x0, z0, x1, z1, top, seed):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            edge = x in (x0, x1) or z in (z0, z1)
            for dy in range(1, top + 1):
                if dy == 1:
                    b = 'black_concrete'
                elif dy == 3 and edge:
                    b = 'orange_concrete'
                elif edge and (x + z + dy) % 5 == 0:
                    b = M + 'vent_duct'
                elif edge and (x * 3 + z * 5 + dy + seed) % 7 == 0:
                    b = M + 'rusted_panel'
                else:
                    b = M + 'metal_panel'
                p.set(x, dy, z, b)
            p.no_furniture.add((x, z))
    for x in range(x0 - 1, x1 + 2):
        for z in range(z0 - 1, z1 + 2):
            if not (x0 <= x <= x1 and z0 <= z <= z1):
                p.set(x, 0, z, 'yellow_concrete' if (x + z) % 2 else 'black_concrete')
    cx = (x0 + x1) // 2
    for z in (z0 + 1, z1 - 1):
        y = top + 1
        while p.get(cx, y, z) is None and y < p.size[1] - 1:
            p.set(cx, y, z, M + 'industrial_pipe', axis='y')
            y += 1
    p.mod('control_panel', cx, 1, z0 - 1, 'north')
    p.no_furniture.add((cx, z0 - 1))


def f_machine_hall(p, R, rooms):
    r = R['h']
    w, d, h = p.size[0], p.size[2], r.h
    machine(p, 7, 8, 11, 16, 6, 1)
    machine(p, 17, 8, 21, 16, 5, 2)
    deck = 7
    ring = [(x, z) for x in range(1, w - 1) for z in range(1, d - 1) if x <= 3 or x >= w - 4 or z >= d - 4]
    bridge = [(x, z) for x in range(4, w - 4) for z in (11, 12, 13)]
    p.flight(4, 3, 0, deck, 'south', width=2, tread='polished_andesite_stairs', deck=M + 'metal_panel')
    catwalk(p, deck, ring + bridge + [(4, 10), (5, 10)])
    for z in range(3, 10):
        p.set(6, min(deck, z - 2) + 1, z, 'iron_bars') if p.get(6, min(deck, z - 2) + 1, z) is None else None
    posts(p, deck, [(3, z) for z in range(2, d - 2, 5)] + [(w - 4, z) for z in range(2, d - 2, 5)] + [(x, d - 4) for x in range(6, w - 5, 5)] +
          [(14, 11), (14, 13), (5, 13), (23, 11), (23, 13)])
    for x in (w - 3, w - 2):
        p.mod('control_panel' if x % 2 else 'broken_control_panel', x, deck + 1, d - 2, 'north')
    for x in range(8, 20, 3):
        p.mod(p.R.choice(['control_panel', 'broken_control_panel', 'server_rack']), x, deck + 1, d - 2, 'north', **({'half': 'lower'} if False else {}))
    p.chest(1, deck + 1, d - 2, 'east', LOOT)
    for z in (4, d - 8):
        p.pipe_run(h - 1, (1, z), (w - 2, z))
    p.pipe_run(h - 2, (w - 2, 1), (w - 2, d - 6))
    for x, z, f in p.ring(r, solid_back=True):
        if (x + z) % 7 == 0:
            p.mount('wall_light' if (x + z) % 14 else 'emergency_lamp', x, 5, z, f)
            p.mount('emergency_lamp', x, 11, z, f)
    for name, x, z, f in (('generator', 13, 3, 'south'), ('generator', 15, 3, 'south'), ('oil_drum', 24, 4, 'west'), ('oil_drum', 25, 4, 'west'),
                          ('jerry_can', 24, 5, 'north'), ('hazard_barrel', 13, 19, 'north'), ('ammo_crate', 16, 19, 'north')):
        p.add(r, name, x, z, f)
    p.chest(22, 1, 18, 'north', LOOT)
    p.litter(r, 8, ['debris', 'scattered_papers', 'blood_pool', 'shell_casings', 'broken_glass'])
    p.body(r, ['corpse_soldier', 'corpse_irradiated'])
    p.body(r, ['corpse_hazmat'], wall=True)


def f_lab(p, R, rooms):
    b = R['b']
    x0, z0, x1, z1 = p.bounds(b)
    for z in range(z0 + 2, z1 - 1, 3):
        for x in range(x0 + 2, x1 - 1):
            if x % 5 != 4 and p.add(b, 'lab_bench', x, z, 'north') and p.chance(0.5):
                p.item(b, 'chemical_flasks', x, z, 'north', dy=2)
    p.wall_run(b, ['specimen_tank', None, 'fuel_rod_rack', None, 'locker', None, None, 'specimen_tank_broken', None, 'filing_cabinet', None], rate=0.8, limit=7)
    p.wall_items(b, 0, ['wall_light', 'radiation_sign', 'wall_light', 'biohazard_sign'], rate=0.12, limit=5, height=4)
    p.litter(b, 4, ['broken_glass', 'scattered_papers', 'blood_pool'])
    p.body(b, ['corpse_scientist', 'corpse_doctor'])
    c = R['c']
    for x, z, f in p.ring(c, solid_back=True)[:3]:
        p.add(c, 'fuel_rod_rack' if p.chance(0.5) else 'hazard_barrel', x, z, f)
    cx, cz = sorted(c.cells)[len(c.cells) // 2]
    p.add(c, 'lab_bench', cx, cz, 'north')
    p.lamps(0, c.h, c.cells, step=3)
    p.lamps(0, b.h, b.cells, step=6)
    std(p, rooms, 'bc')


def f_waste(p, R, rooms):
    n, y = R['n'], R['y']
    for x, z in sorted(n.cells):
        if (x + z) % 2 == 0:
            p.set(x, n.h - 1, z, 'iron_bars')
        p.set(x, 0, z, M + 'metal_grate')
    p.wall_items(n, 0, ['radiation_sign', 'emergency_lamp'], rate=0.5, limit=2)
    x0, z0, x1, z1 = p.bounds(y)
    for z in range(z0 + 1, z1, 2):
        for x in range(x0 + 1, x1):
            if (x - x0) % 4 == 3:
                p.set(x, 0, z, 'yellow_concrete')
                continue
            if p.chance(0.8):
                p.add(y, 'waste_drum' if p.chance(0.7) else 'hazard_barrel', x, z, p.R.choice(HORIZ))
    for x in range(x1 - 3, x1 + 1):
        for dy in (1, 2):
            if p.fits(y, [(x, z1)]) or dy == 2:
                p.set(x, dy, z1, M + ('container_orange' if dy == 1 else 'container_gray'))
                p.no_furniture.add((x, z1))
    for _ in range(4):
        x, z = p.R.choice(sorted(y.cells))
        p.set(x, 0, z, 'verdant_froglight')
    p.wall_items(y, 0, ['radiation_sign', 'emergency_lamp', 'wall_light'], rate=0.15, limit=6, height=4)
    p.pipe_run(y.h - 1, (x0, z0 + 2), (x1, z0 + 2))
    p.chest(x0, 1, z1, 'east', LOOT)
    p.body(y, ['corpse_irradiated', 'corpse_hazmat'])
    p.lamps(0, y.h, y.cells, step=7)


def f_quarantine(p, R, rooms):
    u = R['u']
    x0, z0, x1, z1 = p.bounds(u)
    for x in range(x0 + 2, x1 - 1, 4):
        p.desk(u, x, z0 + 4, 'north', top='computer_monitor')
        p.add(u, 'broken_control_panel' if p.chance(0.5) else 'control_panel', x + 1, z0 + 4, 'north')
    cells = [r for r in rooms if r.kind in 'zZ']
    for i, c in enumerate(cells):
        cx0, cz0, cx1, cz1 = p.bounds(c)
        if i % 3 == 1:
            for x in range(cx0, cx1 + 1):
                for dy in (1, 2, 3):
                    if p.get(x, dy, cz0 - 1) and 'glass' in p.get(x, dy, cz0 - 1) and p.chance(0.7):
                        p.blocks.pop((x, dy, cz0 - 1), None)
            p.mod('broken_glass', cx0 + 1, 1, cz0 - 2, 'north')
            p.blood(cx0 + 1, 1, cz0)
        else:
            p.add(c, 'stretcher', cx0, cz1 - 1, 'south')
            p.add(c, p.R.choice(['corpse_patient', 'body_bag', 'corpse_irradiated']), cx1, cz1, 'north')
        p.add(c, 'iv_stand', cx1, cz0, 'north')
        p.set((cx0 + cx1) // 2, c.h - 1, (cz0 + cz1) // 2, 'verdant_froglight')
    p.wall_items(u, 0, ['emergency_lamp', 'biohazard_sign', 'level_sign_3', 'emergency_lamp', 'radiation_sign'], rate=0.2, limit=6, height=4)
    p.wall_run(u, ['specimen_tank', None, 'locker', None, None, 'specimen_tank_broken', None, 'filing_cabinet'], rate=0.7, limit=5)
    p.chest(x1, 1, z0, 'west', LOOT)
    p.litter(u, 6, ['broken_glass', 'blood_pool', 'scattered_papers', 'debris', 'blood_splatter'])
    p.body(u, ['corpse_hazmat', 'corpse_scientist', 'corpse_doctor'])
    p.lamps(0, u.h, u.cells, step=7)


def f_observation(p, R, rooms):
    u, y = R['u'], R['y']
    x0, z0, x1, z1 = p.bounds(u)
    for x in range(x0 + 1, x1, 2):
        p.add(u, 'broken_control_panel' if p.chance(0.6) else 'control_panel', x, z1, 'north')
        if p.chance(0.5):
            p.add(u, 'office_chair', x, z1 - 1, 'south')
    for x in range(x0, x1 + 1):
        for dy in (1, 2, 3):
            if p.chance(0.45) and 'glass' in (p.get(x, dy, z1 + 1) or ''):
                p.blocks.pop((x, dy, z1 + 1), None)
    yx0, yz0, yx1, yz1 = p.bounds(y)
    cx, cz = (yx0 + yx1) // 2, (yz0 + yz1) // 2
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for dy in range(1, y.h):
                core = dx == 0 and dz == 0
                p.set(cx + dx, dy, cz + dz, 'verdant_froglight' if core else M + 'reactor_casing' if dy % 3 else 'lime_stained_glass')
            p.no_furniture.add((cx + dx, cz + dz))
    for x, z in sorted(y.cells):
        if (x, z) not in p.no_furniture and p.chance(0.25):
            p.set(x, 0, z, 'lime_stained_glass' if p.chance(0.5) else 'verdant_froglight')
    p.rubble(u, x0 + 1, z0 + 2, 3, 3)
    for x in range(x0, x0 + 4):
        for z in range(z0, z0 + 4):
            if p.chance(0.6):
                p.set(x, u.h, z, 'cobbled_deepslate')
                if p.chance(0.4) and p.get(x, u.h - 1, z) is None:
                    p.set(x, u.h - 1, z, 'cobbled_deepslate_slab', type='top', waterlogged='false')
    p.wall_items(u, 0, ['emergency_lamp', 'radiation_sign'], rate=0.2, limit=3, height=4)
    p.wall_items(y, 0, ['emergency_lamp'], rate=0.1, limit=2, height=4)
    p.wall_run(u, ['filing_cabinet', None, 'server_rack', None, None, 'locker'], rate=0.6, limit=3)
    p.chest(x1, 1, z0, 'west', LOOT)
    p.litter(u, 5, ['broken_glass', 'debris', 'scattered_papers', 'blood_pool'])
    p.body(u, ['corpse_rubble', 'corpse_scientist'])
    p.body(y, ['corpse_irradiated'])


TEXT['lab'] = '\n'.join(['#' * 19] + ['#' + 'b' * 11 + ('D' if z == 3 else '+') + 'ccccc#' for z in range(1, 6)] + ['#' + 'b' * 11 + '#######'] +
                        ['#' + 'b' * 11 + ('D' if z == 9 else '#') + 'sssss#' for z in range(7, 12)] + ['#' * 19])
TEXT['waste'] = '\n'.join(['#' * 17, '######nnnnn######', '######nnnnn######', '######nnnnn######', '#######OOO#######'] + ['#' + 'y' * 15 + '#'] * 13 + ['#' * 17])
TEXT['quarantine'] = '\n'.join(['#' * 23] + ['#' + 'u' * 21 + '#'] * 9 + ['#++D+++#++D+++#++D+++##', ] + ['#zzzzzz#ZZZZZZ#zzzzzz##'] * 5 + ['#' * 23])
TEXT['observation'] = '\n'.join(['#' * 17] + ['#' + 'u' * 15 + '#'] * 6 + ['#' + '+' * 13 + 'D+#'] + ['#' + 'y' * 15 + '#'] * 7 + ['#' * 17])


def f_tank_hall(p, R, rooms):
    r = R['h']
    w, d, h = p.size[0], p.size[2], r.h
    for i, x0 in enumerate((5, 12, 19)):
        machine(p, x0, 8, x0 + 4, 12, 9 - i, 3 + i)
        p.pipe_run(10, (x0 + 2, 13), (x0 + 2, d - 6))
    deck = 6
    ring = [(x, z) for x in range(1, w - 1) for z in range(d - 5, d - 1)] + [(x, z) for x in (1, 2, 3) for z in range(4, d - 5)]
    p.flight(1, 2, 0, deck, 'east', width=2, tread='polished_andesite_stairs', deck=M + 'metal_panel')
    catwalk(p, deck, ring + [(x, z) for x in range(1, 9) for z in (2, 3)])
    posts(p, deck, [(3, z) for z in range(6, d - 5, 5)] + [(x, d - 5) for x in range(5, w - 2, 5)])
    for x in range(8, w - 3, 3):
        p.mod(p.R.choice(['control_panel', 'broken_control_panel']), x, deck + 1, d - 2, 'north')
    p.chest(w - 2, deck + 1, d - 2, 'west', STORAGE)
    p.pipe_run(h - 1, (1, 5), (w - 2, 5))
    for x, z, f in p.ring(r, solid_back=True):
        if (x + z) % 7 == 0:
            p.mount('wall_light' if (x + z) % 14 else 'emergency_lamp', x, 4, z, f)
            p.mount('emergency_lamp', x, 10, z, f)
    for name, x, z, f in (('oil_drum', w - 2, 2, 'west'), ('oil_drum', w - 2, 3, 'west'), ('hazard_barrel', w - 3, 2, 'west'), ('generator', 14, 3, 'south'),
                          ('jerry_can', 16, 3, 'south')):
        p.add(r, name, x, z, f)
    p.litter(r, 8, ['debris', 'blood_pool', 'shell_casings', 'scattered_papers'])
    p.body(r, ['corpse_irradiated', 'corpse_soldier'])


def f_annex(p, R, rooms):
    r = R['h']
    w, d, h = p.size[0], p.size[2], r.h
    for px in (7, w - 8):
        for pz in (7, d - 8):
            for x in (px - 1, px, px + 1):
                for z in (pz - 1, pz, pz + 1):
                    core = x == px and z == pz
                    for dy in range(1, h):
                        p.set(x, dy, z, 'verdant_froglight' if core else 'lime_stained_glass' if dy % 4 == 2 and (x == px or z == pz) else M + 'reactor_casing')
                    p.no_furniture.add((x, z))
    cx, cz = w // 2, d // 2
    for x in range(cx - 3, cx + 4):
        for z in range(cz - 3, cz + 4):
            edge = max(abs(x - cx), abs(z - cz)) == 3
            p.set(x, 0, z, M + 'reactor_casing' if edge else 'lime_stained_glass' if (x + z) % 2 else 'verdant_froglight')
    deck = 6
    ring = [(x, z) for x in range(1, w - 1) for z in (1, 2, 3)] + [(x, z) for x in (w - 4, w - 3, w - 2) for z in range(4, d - 1)]
    ring = [c for c in ring if not (c[0] >= w - 4 and d // 2 - 2 <= c[1] <= d // 2 + 1)]
    p.flight(1, 5, 0, deck, 'south', width=2, tread='polished_blackstone_stairs', deck='polished_deepslate')
    catwalk(p, deck, ring + [(1, 4), (2, 4)])
    posts(p, deck, [(x, 3) for x in range(5, w - 4, 5)] + [(w - 4, z) for z in range(6, d - 2, 5) if not d // 2 - 3 <= z <= d // 2 + 2], block='polished_deepslate_wall')
    p.chest(w - 2, deck + 1, d - 2, 'north', LABS)
    for x in range(6, w - 6, 3):
        p.mod('broken_control_panel' if p.chance(0.6) else 'control_panel', x, deck + 1, 1, 'south')
    p.rubble(r, w - 3, d // 2, 3, 3)
    for x, z, f in p.ring(r, solid_back=True):
        if (x + z) % 6 == 0:
            p.mount('emergency_lamp', x, 4, z, f)
    for name, x, z, f in (('waste_drum', 1, d - 2, 'east'), ('waste_drum', 2, d - 2, 'north'), ('hazard_barrel', 12, d - 2, 'north'), ('body_bag', 10, 12, 'east')):
        p.add(r, name, x, z, f)
    p.litter(r, 10, ['debris', 'blood_pool', 'broken_glass', 'blood_splatter'])
    p.body(r, ['corpse_irradiated', 'corpse_scientist'])
    p.body(r, ['corpse_hazmat'])


def level2(preview=False):
    for v in (0, 1, 2):
        corridor(2, 'main_%d' % v, True, v, seed=210 + v)
    for v in (0, 1, 2, 3):
        corridor(2, 'corridor_%d' % v, False, v, seed=220 + v)
    node(2, 'main_cross', [('north', MAIN), ('south', MAIN), ('west', CORR), ('east', CORR)], True, seed=230)
    node(2, 'corner', [('north', CORR), ('east', CORR)], seed=231)
    node(2, 'tee', [('north', CORR), ('east', CORR), ('west', CORR)], seed=232)
    for name, kind in (('main_end', MAIN), ('corridor_end', CORR), ('door_end', DOOR), ('gate_end', GATE)):
        plug(2, name, kind)
    room(2, 'machine_hall', 29, 23, 15, f_machine_hall, GATE, '\n'.join(['#' * 29] + ['#' + 'h' * 27 + '#'] * 21 + ['#' * 29]), door_x=14, seed=241, preview=preview)
    room(2, 'lab', 19, 13, 7, f_lab, text=TEXT['lab'], door_x=6, seed=242, floors={'b': 'white_concrete', 'c': 'white_concrete'}, preview=preview)
    room(2, 'waste_store', 17, 19, 8, f_waste, text=TEXT['waste'], seed=243, preview=preview)
    room(2, 'workshop', 15, 13, 7, auto, text=box(15, 13, 'x'), seed=244, preview=preview, loot=STORAGE)
    room(2, 'tank_hall', 27, 21, 13, f_tank_hall, GATE, box(27, 21, 'h'), seed=245)
    ROOMS[2] += [('lab', 2), ('waste_store', 2), ('workshop', 1)]
    HALLS[2] += [('machine_hall', 2), ('tank_hall', 2)]
    catalog(2)


def level3(preview=False):
    for v in (0, 1, 2):
        corridor(3, 'main_%d' % v, True, v, seed=310 + v)
    for v in (0, 1, 2, 3):
        corridor(3, 'corridor_%d' % v, False, v, seed=320 + v)
    node(3, 'main_cross', [('north', MAIN), ('south', MAIN), ('west', CORR), ('east', CORR)], True, seed=330)
    node(3, 'corner', [('north', CORR), ('east', CORR)], seed=331)
    node(3, 'tee', [('north', CORR), ('east', CORR), ('west', CORR)], seed=332)
    for name, kind in (('main_end', MAIN), ('corridor_end', CORR), ('door_end', DOOR), ('gate_end', GATE)):
        plug(3, name, kind)
    room(3, 'quarantine_lab', 23, 17, 8, f_quarantine, GATE, TEXT['quarantine'], seed=341, preview=preview)
    room(3, 'observation', 17, 16, 7, f_observation, text=TEXT['observation'], seed=342, preview=preview)
    room(3, 'reactor_annex', 25, 21, 13, f_annex, GATE, box(25, 21, 'h'), seed=343)
    ROOMS[3] += [('observation', 2)]
    HALLS[3] += [('quarantine_lab', 2), ('reactor_annex', 2)]
    catalog(3)


def entry(level, seed=1):
    p = Piece('l%d/entry' % level, 9, 8, 5, level, seed)
    p.plan(0, 7, 0, 0, shell(9, 5))
    p.gate(4, 0, 'north', MAIN, None, frame=False, jig=False)
    p.gate(4, 4, 'south', MAIN, pool('l%d/main' % level), frame=False)
    p.mount(p.pal['sign'], 1, 3, 2, 'east')
    p.mount('radiation_sign', 7, 3, 2, 'west')
    p.jigs.append((4, 0, 2, 'down', ENTRY, None, 0))
    return p.deliver()


def approach(seed=350, preview=False):
    W, D, H = 13, 27, 10
    p = Piece('l3/approach', W, H + 1, D, 3, seed)
    r = p.plan(0, H, 0, 0, shell(W, D, 'q'))[0]
    p.gate(6, 0, 'north', GATE, None)
    p.gate(6, D - 1, 'south', BOSS, pool('boss_hall'), priority=3)
    for z in (8, 18):
        for x in range(1, W - 1):
            side = abs(x - 6) > 2
            for dy in range(1, 8):
                if side or dy >= 6:
                    p.set(x, dy, z, M + 'blast_door')
            p.set(x, 0, z, 'yellow_concrete' if x % 2 else 'black_concrete')
            p.no_furniture.add((x, z))
        for x in (3, 9):
            p.mount('emergency_lamp', x, 4, z - 1, 'north')
            p.mount('emergency_lamp', x, 4, z + 1, 'south')
    for x in (2, 3, 4, 8, 9, 10):
        p.add(r, 'sandbag', x, 13, 'north')
        if x in (3, 9):
            p.mod('sandbag', x, 2, 13, 'north')
    for z in range(2, D - 2, 4):
        p.mount('emergency_lamp' if z % 8 else 'wall_light', 1, 4, z, 'east')
        p.mount('radiation_sign' if z % 8 else 'emergency_lamp', W - 2, 4, z, 'west')
    p.mount('banner_quarantine', 1, 3, 13, 'east')
    p.mount('level_sign_3', W - 2, 3, 3, 'west')
    p.mount('blood_writing_no_way_out', W - 2, 2, 22, 'west')
    p.pipe_run(H - 1, (2, 1), (2, D - 2))
    p.pipe_run(H - 1, (W - 3, 1), (W - 3, D - 2))
    for name, x, z, f in (('corpse_soldier', 5, 11, 'east'), ('corpse_hazmat', 9, 15, 'north'), ('corpse_soldier_sitting', 1, 16, 'east'), ('ammo_crate', 2, 14, 'north'),
                          ('waste_drum', 10, 21, 'west'), ('hazard_barrel', 11, 21, 'west'), ('body_bag', 3, 22, 'north'), ('body_bag', 3, 4, 'east')):
        p.add(r, name, x, z, f)
    p.litter(r, 10, ['shell_casings', 'blood_pool', 'blood_splatter', 'debris', 'shell_casings'])
    p.lamps(0, H, r.cells, step=9)
    return p.deliver(preview=4 if preview else False)


def boss_hall(seed=601, preview=False):
    W, D, H = 47, 57, 21
    p = Piece('boss_hall', W, H + 1, D, 3, seed)
    r = p.plan(0, H, 0, 0, shell(W, D, 'R'))[0]
    p.gate(0, 28, 'west', BOSS, None)
    cx, cz = 23, 28
    for x in range(1, W - 1):
        for z in range(1, D - 1):
            d = max(abs(x - cx), abs(z - cz))
            if d <= 4:
                b = 'verdant_froglight' if (x + z) % 3 == 0 else 'lime_stained_glass'
            elif d == 5:
                b = M + 'reactor_casing'
            elif d == 9:
                b = 'lime_concrete' if (x + z) % 6 else 'black_concrete'
            else:
                b = 'polished_blackstone' if ((x // 2) + (z // 2)) % 2 else 'polished_deepslate'
            p.set(x, 0, z, b)
    for x in range(cx - 4, cx + 5):
        for z in range(cz - 4, cz + 5):
            edge = max(abs(x - cx), abs(z - cz)) == 4
            for y in range(10, H):
                if edge:
                    b = 'lime_stained_glass' if 13 <= y <= 15 and (x + z) % 2 else M + 'reactor_casing'
                else:
                    b = 'verdant_froglight' if 13 <= y <= 15 or (y == 10 and (x + z) % 2) else 'black_concrete' if y > 10 else M + 'reactor_casing'
                p.set(x, y, z, b)
            if max(abs(x - cx), abs(z - cz)) <= 2:
                ring = max(abs(x - cx), abs(z - cz)) == 2
                for y in (8, 9):
                    p.set(x, y, z, M + 'reactor_casing' if ring else 'verdant_froglight')
    for px in (11, 35):
        for pz in (15, 41):
            for x in range(px - 1, px + 2):
                for z in range(pz - 1, pz + 2):
                    corner = x != px and z != pz
                    for y in range(1, H):
                        p.set(x, y, z, 'black_concrete' if y == 1 else 'lime_concrete' if y in (2, 9, 18) else M + 'rusted_panel' if corner and y < 5 else 'polished_deepslate')
                    p.no_furniture.add((x, z))
            for f in HORIZ:
                dx, dz = STEP[f]
                p.mount('emergency_lamp', px + 2 * dx, 5, pz + 2 * dz, f)
                p.mount('wall_light' if (px + pz) % 3 else 'emergency_lamp', px + 2 * dx, 12, pz + 2 * dz, f)
    deck = 8
    booth = {(x, z) for x in range(37, W - 1) for z in range(47, D - 1)}
    ring = {(x, z) for x in range(1, W - 1) for z in range(1, D - 1) if x <= 4 or x >= W - 5 or z <= 4 or z >= D - 5}
    ring -= {(x, z) for x in range(20, 27) for z in range(D - 5, D - 1)}
    ring -= booth
    p.flight(39, 22, 0, deck, 'north', width=3, tread='polished_blackstone_stairs', deck='polished_deepslate')
    p.flight(5, 36, 0, deck, 'south', width=3, tread='polished_blackstone_stairs', deck='polished_deepslate')
    ring |= {(x, z) for x in (39, 40, 41) for z in (13, 14)} | {(x, z) for x in (5, 6, 7) for z in (44, 45)}
    for x, z in booth:
        p.set(x, deck, z, M + 'metal_panel')
    catwalk(p, deck, ring)
    for x, z in booth:
        p.set(x, deck, z, M + 'metal_panel')
        p.set(x, deck + 7, z, M + 'metal_panel')
        wall = x == 37 or z == 47
        door = (x == 37 and 52 <= z <= 54) or (z == 47 and 42 <= x <= 44)
        if wall and not door:
            for y in range(deck + 1, deck + 7):
                p.set(x, y, z, 'lime_stained_glass' if deck + 2 <= y <= deck + 4 and (x + z) % 4 else 'polished_deepslate')
        elif wall:
            p.set(x, deck + 6, z, 'polished_deepslate')
    posts(p, deck, [(4, z) for z in range(6, D - 5, 6)] + [(W - 5, z) for z in range(6, D - 5, 6)] + [(x, 4) for x in range(8, W - 6, 6)] +
          [(x, D - 5) for x in range(8, 20, 6)] + [(x, D - 5) for x in range(27, 37, 5)] + [(37, 50), (41, 47), (39, 13), (41, 13), (5, 45), (7, 45)],
          block='polished_deepslate_wall')
    for x in range(14, 33, 2):
        p.mod('broken_control_panel' if p.chance(0.5) else 'control_panel', x, deck + 1, 1, 'south')
    for x in range(39, W - 2, 2):
        p.mod('broken_control_panel' if p.chance(0.4) else 'control_panel', x, deck + 1, D - 2, 'north')
    p.mod('office_chair', 40, deck + 1, D - 4, 'south')
    p.mod('corpse_scientist', 43, deck + 1, 50, 'north')
    p.chest(W - 2, deck + 1, 49, 'west', RARE)
    p.chest(2, deck + 1, 2, 'south', RARE)
    for x, z, f in p.ring(r, solid_back=True):
        if (x + z) % 8 == 0:
            p.mount('emergency_lamp', x, 4, z, f)
            p.mount('emergency_lamp' if (x + z) % 16 else 'wall_light', x, 13, z, f)
    p.mount('banner_quarantine', W - 2, 2, 28, 'west')
    p.mount('banner_biohazard', 23, 2, 1, 'south')
    p.mount('radiation_sign', 1, 6, 24, 'east')
    p.mount('radiation_sign', 1, 6, 32, 'east')
    for z in (10, 46):
        p.pipe_run(H - 1, (1, z), (W - 2, z))
    p.rubble(r, 23, 53, 4, 3)
    p.rubble(r, 3, 3, 2, 2)
    p.rubble(r, 43, 3, 2, 2)
    for name, x, z, f in (('corpse_hazmat', 8, 25, 'east'), ('corpse_irradiated', 16, 34, 'north'), ('corpse_soldier', 30, 20, 'west'), ('corpse_irradiated', 28, 44, 'east'),
                          ('waste_drum', 2, 20, 'east'), ('waste_drum', 2, 21, 'east'), ('hazard_barrel', 44, 30, 'west'), ('waste_drum', 20, 2, 'south'),
                          ('corpse_soldier', 12, 48, 'north'), ('ammo_crate', 44, 31, 'west')):
        p.add(r, name, x, z, f)
    p.litter(r, 26, ['debris', 'blood_pool', 'blood_splatter', 'shell_casings', 'broken_glass', 'debris'])
    p.lamps(0, H, [(x, z) for x in range(1, W - 1) for z in range(1, D - 1) if max(abs(x - cx), abs(z - cz)) > 5], step=9)
    report = p.deliver(preview=False)
    import player
    blocks = {k: v for k, v in p.blocks.items() if v[0] not in ('air', 'jigsaw')}
    seen, jumps = player.explore(blocks, p.entry)
    up = {(x, z) for x, z, h in seen if abs(h - deck - 1) < 0.1}
    print('  arena: floor cells %d, catwalk cells reached %d of %d, booth reached %s' % (sum(1 for x, z, h in seen if abs(h - 1) < 0.1), len(up & ring), len(ring),
                                                                                         (40, 51) in up))
    return report


def use(p, level):
    p.level, p.pal = level, PAL[level]


def silo(seed=501):
    W, D, TOP = 21, 28, 64
    L3, L2, L1 = 0, 26, 46
    p = Piece('silo', W, TOP + 1, D, 1, seed)
    for x in range(1, 9):
        for z in range(1, 7):
            for y in range(1, TOP + 1):
                p.blocks.pop((x, y, z), None)
    floors = {1: (L1, 7), 2: (L2, 13), 3: (L3, 9)}
    halls = {}
    for level, (y, h) in floors.items():
        use(p, level)
        g = Grid(W, D, '#')
        g.fill(1, 1, 8, 6, '_').fill(10, 2, 19, 6, 'c').put('A', (12, 1), (13, 1), (15, 1), (16, 1)).put('O', (1, 7), (2, 7), (14, 7), (15, 7), (16, 7))
        g.fill(1, 8, 19, 26, 'Y')
        if level == 1:
            g.fill(4, 11, 16, 23, '=').fill(5, 12, 15, 22, '_')
        rooms = {r.kind: r for r in p.plan(y, h, 0, 0, g)}
        halls[level] = rooms['Y']
        lv = 'l%d/' % level
        east = (GATE, pool('l3/approach'), 3) if level == 3 else (MAIN, pool(lv + 'main'), 1)
        p.gate(W - 1, 17, 'east', east[0], east[1], y=y, priority=east[2], frame=level == 3)
        p.gate(0, 17, 'west', MAIN, pool(lv + 'main'), y=y, frame=False)
        if level == 2:
            p.gate(10, D - 1, 'south', GATE, pool(lv + 'halls'), y=y)
        else:
            p.gate(10, D - 1, 'south', CORR, pool(lv + 'corridors'), y=y, frame=False)
        c = rooms['c']
        for x in (11, 14, 17):
            p.mount(p.pal['sign'] if x == 14 else 'wall_light' if level < 3 else 'emergency_lamp', x, y + 3, 2, 'south')
        p.wall_run(c, [None, 'metal_bench', None, 'trash_bin', None, 'vending_machine' if level == 1 else 'locker', None], rate=0.7, limit=3)
        p.lamps(y, h, c.cells, step=4)
        p.mount(p.pal['sign'], 3, y + 3, 8, 'south')
    use(p, 1)
    levels = [(0, 6), (6, 6), (12, 6), (18, 8), (26, 6), (32, 6), (38, 8), (46, 6), (52, 6), (58, 6)]
    p.ustair(1, 1, levels, 3, 8, tread='polished_andesite_stairs', deck='smooth_stone')
    for x in range(5, 16):
        for z in range(12, 23):
            for y in range(L2 + 1, TOP + 1):
                p.blocks.pop((x, y, z), None)
    for x in range(4, 17):
        for z in range(11, 24):
            if x in (4, 16) or z in (11, 23):
                for y in list(range(L2 + 13, L1)) + list(range(L1 + 7, TOP + 1)):
                    p.set(x, y, z, 'yellow_concrete' if y % 8 == 0 else 'black_concrete' if y % 8 == 1 else 'gray_concrete')
    use(p, 2)
    y = L2
    for x in range(7, 14):
        for z in range(14, 21):
            ring = max(abs(x - 10), abs(z - 17)) == 3
            p.set(x, y, z, ('yellow_concrete' if (x + z) % 2 else 'black_concrete') if ring else 'polished_blackstone')
            p.no_furniture.add((x, z))
    p.mod('missile', 10, y + 1, 17, 'north')
    hall = halls[2]
    for x, z, f in ((2, 9, 'south'), (18, 9, 'south'), (2, 25, 'north'), (18, 25, 'north')):
        p.add(hall, 'searchlight', x, z, f, lit='true' if p.chance(0.6) else 'false')
    for x, z, f in p.ring(hall, solid_back=True):
        if (x + z) % 6 == 0:
            p.mount('wall_light' if (x + z) % 12 else 'emergency_lamp', x, y + 5, z, f)
    p.pipe_run(y + 11, (1, 9), (19, 9))
    p.pipe_run(y + 11, (1, 25), (19, 25))
    for name, x, z, f in (('oil_drum', 1, 12, 'east'), ('oil_drum', 1, 13, 'east'), ('hazard_barrel', 19, 21, 'west'), ('generator', 19, 12, 'west'),
                          ('control_panel', 6, 26, 'north'), ('control_panel', 7, 26, 'north'), ('corpse_soldier', 5, 20, 'north'), ('ammo_crate', 15, 26, 'north')):
        p.add(hall, name, x, z, f)
    p.litter(hall, 8, ['debris', 'scattered_papers', 'shell_casings', 'blood_pool'])
    use(p, 1)
    hall = halls[1]
    y = L1
    p.wall_run(hall, ['metal_bench', None, None, None, 'trash_bin', None, None, None, None, 'filing_cabinet', None, None, None], rate=0.7, limit=5)
    p.wall_items(hall, y, ['poster_evacuate', 'radiation_sign', 'security_camera', 'poster_helcar'], rate=0.08, limit=4)
    p.lamps(y, 7, hall.cells, step=4)
    p.litter(hall, 5)
    c = [r for r in p.rooms if r.kind == 'c' and r.y == L1][0]
    p.chest(19, y + 1, 6, 'west', FILE)
    p.set(19, y + 2, 5, 'dark_oak_wall_sign', facing='west', waterlogged='false')
    text = {'messages': [json.dumps({'translate': 'sign.deadmeridian.classified.%d' % i}) for i in range(1, 5)], 'color': 'red', 'has_glowing_text': False}
    p.nbt[(19, y + 2, 5)] = {'id': 'minecraft:sign', 'is_waxed': True, 'front_text': text,
                             'back_text': {'messages': ['""'] * 4, 'color': 'black', 'has_glowing_text': False}}
    p.keep.add((19, y + 2, 5))
    p.item(c, 'filing_cabinet', 19, 5, 'west')
    p.item(c, 'corpse_guard', 17, 5, 'north')
    use(p, 3)
    hall = halls[3]
    y = L3
    for px in (6, 14):
        for pz in (13, 21):
            for x in (px, px + 1):
                for z in (pz, pz + 1):
                    for dy in range(1, 9):
                        p.set(x, dy, z, 'lime_concrete' if dy in (2, 7) else 'polished_deepslate')
                    p.no_furniture.add((x, z))
    for x, z, f in p.ring(hall, solid_back=True):
        if (x + z) % 5 == 0:
            p.mount('emergency_lamp', x, y + 4, z, f)
    p.mount('banner_quarantine', 10, y + 2, 8, 'south')
    p.mount('banner_biohazard', 1, y + 2, 12, 'east')
    for name, x, z, f in (('sandbag', 16, 16, 'west'), ('sandbag', 16, 17, 'west'), ('sandbag', 16, 18, 'west'), ('corpse_hazmat', 12, 17, 'east'),
                          ('corpse_soldier', 9, 24, 'north'), ('waste_drum', 1, 25, 'east'), ('waste_drum', 2, 26, 'north'), ('body_bag', 4, 9, 'east'),
                          ('body_bag', 6, 9, 'east'), ('hazard_barrel', 19, 9, 'west')):
        p.add(hall, name, x, z, f)
    p.litter(hall, 12, ['blood_pool', 'blood_splatter', 'debris', 'shell_casings', 'broken_glass'])
    p.lamps(y, 9, hall.cells, step=7)
    use(p, 1)
    p.entry = (2, L1 + 1, 3)
    p.vertical(0, TOP, 0, 'up', None)
    report = p.deliver()
    import player
    blocks = {k: v for k, v in p.blocks.items() if v[0] not in ('air', 'jigsaw')}
    seen, jumps = player.explore(blocks, (1, TOP + 1, 3))
    got = {round(h) for x, z, h in seen}
    print('  silo: from top deck reached levels L1 %s L2 %s L3 %s, cells %d' % (L1 + 1 in got, L2 + 1 in got, L3 + 1 in got, len(seen)))
    return report


def park(p, name, x, z, facing):
    w, h, length = VEHICLE_SIZES[name]
    cells = []
    for k in range(length):
        for j in range(h):
            for i in range(w):
                dx, dz = i - (w - 1) // 2, k
                ox, oz = {'north': (dx, dz), 'east': (-dz, dx), 'south': (-dx, -dz), 'west': (dz, -dx)}[facing]
                cells.append((x + ox, 1 + j, z + oz))
    if any(p.get(*c) is not None for c in cells) or any(not full(p.get(c[0], 0, c[2])) for c in cells):
        print('  vehicle skipped (no room):', name, x, z)
        return False
    p.vehicle(name, x, 1, z, facing)
    p.no_furniture |= {(c[0], c[2]) for c in cells}
    return True


def fence(p, x, z):
    if (x + z) % 4 == 0:
        for y in range(1, 4):
            p.set(x, y, z, 'andesite_wall', up='true', north='none', south='none', east='none', west='none', waterlogged='false')
        p.mod('barbed_wire', x, 4, z, 'north')
    else:
        for y in range(1, 4):
            p.set(x, y, z, 'iron_bars')


def surface(seed=701):
    S, SY, OX, OZ = 65, 24, 22, 14
    p = Piece('surface', S, SY, S, 1, seed)
    p.blocks = {}
    hatch = (27, 26, 37, 36)

    def ground(x, z):
        n = p.n(x, z, 4)
        if x < 2 or x > 62 or z < 2 or z > 62:
            return 'grass_block' if n < 0.6 else 'coarse_dirt' if n < 0.8 else 'gravel'
        if hatch[0] - 1 <= x <= hatch[2] + 1 and hatch[1] - 1 <= z <= hatch[3] + 1:
            return 'yellow_concrete' if (x + z) % 2 else 'black_concrete'
        if 29 <= x <= 35 and z >= 39:
            if x == 32 and z % 4 < 2:
                return 'yellow_concrete'
            return 'gravel' if n > 0.88 else 'cobblestone' if n > 0.8 else 'gray_concrete'
        if 5 <= x <= 21 and 47 <= z <= 59:
            if x % 4 == 1 and (48 <= z <= 52 or 54 <= z <= 58):
                return 'white_concrete'
            return 'gravel' if n > 0.86 else 'gray_concrete'
        if 46 <= x <= 58 and 14 <= z <= 23:
            return 'gravel' if n < 0.7 else 'coarse_dirt'
        return 'gravel' if n > 0.88 else 'stone' if n > 0.8 else 'light_gray_concrete'
    p.ground(ground)
    for x in range(hatch[0], hatch[2] + 1):
        for z in range(hatch[1], hatch[3] + 1):
            p.blocks.pop((x, 0, z), None)
            p.keep.add((x, 0, z))
    for x in range(hatch[0] - 1, hatch[2] + 2):
        for z in range(hatch[1] - 1, hatch[3] + 2):
            if x in (hatch[0] - 1, hatch[2] + 1) or z in (hatch[1] - 1, hatch[3] + 1):
                p.set(x, 1, z, 'iron_bars')
                p.no_furniture.add((x, z))
    for k in range(2, 63):
        for x, z in ((k, 2), (k, 62), (2, k), (62, k)):
            if not (z == 62 and 29 <= x <= 35):
                fence(p, x, z)
    for x in (28, 36):
        for y in range(1, 5):
            p.set(x, y, 62, 'polished_andesite')
        p.mount('radiation_sign', x, 3, 61, 'north')
    for x in range(29, 33):
        p.set(x, 2, 62, 'red_terracotta' if x % 2 else 'white_terracotta')
    g = shell(25, 13, 'c')
    g.fill(3, 4, 10, 9, '_').fill(13, 1, 19, 3, '#').put('A', (14, 3), (15, 3), (17, 3), (18, 3)).put('O', (11, 12), (12, 12), (13, 12))
    g.h(12, 3, 8, '+').h(12, 16, 21, '+').v(0, 4, 8, '+').v(24, 4, 8, '+')
    head = p.plan(0, 7, 20, 11, g)[0]
    for x in range(23, 31):
        for z in range(15, 21):
            p.set(x, 7, z, p.pal['ceil'])
            p.keep.add((x, 0, z))
            p.no_furniture.add((x, z))
        p.set(x + 1, 1, 14, 'iron_bars')
        p.set(x + 1, 1, 21, 'iron_bars')
    for z in range(14, 22):
        p.set(31, 1, z, 'iron_bars')
        p.no_furniture |= {(31, z), (22, z)}
    for x in range(24, 31):
        for z in range(15, 21):
            p.blocks.pop((x, 0, z), None)
    for z in range(15, 21):
        p.stairs(23, 0, z, 'west', block='polished_andesite_stairs')
    for x in (35, 36, 37):
        p.add(head, 'metal_table', x, 19)
    p.item(head, 'computer_monitor', 36, 19, 'south', dy=2, lit='false')
    p.add(head, 'office_chair', 36, 18, 'south')
    p.wall_run(head, ['locker', 'locker', None, None, 'vending_machine', None, None, 'metal_bench', None, None, 'trash_bin', None, None], rate=0.8, limit=7)
    p.mount('level_sign_1', 26, 3, 12, 'south')
    p.mount('radiation_sign', 29, 3, 12, 'south')
    p.mount('poster_evacuate', 41, 3, 22, 'north')
    p.chest(43, 1, 21, 'west', LOOT)
    p.add(head, 'corpse_guard', 34, 16, 'north')
    p.lights(head, step=5)
    p.litter(head, 6)
    lower = parse('\n'.join(['#' * 15] + ['#' + 'c' * 13 + ('O' if z in (2, 3) else '#') for z in range(1, 6)] + ['###D####OO#####'] +
                            ['#ooooo#hhhhhhh#'] * 9 + ['#' * 15]))
    lower.v(0, 2, 4, '+').v(0, 9, 13, '+').h(16, 2, 4, '+')
    upper = parse('\n'.join(['#' * 15] + ['#ppppppp#aaaaa#'] * 5 + ['#######D###D###'] + ['#lllll' + ('D' if z == 9 else '#') + 'CCCCCCC#' for z in range(7, 12)] +
                            ['#lllll#CC_____#'] * 4 + ['#' * 15]))
    upper.v(0, 2, 4, '+').v(0, 9, 13, '+').h(0, 3, 6, '+').h(0, 10, 12, '+').v(14, 2, 4, '+').h(16, 2, 4, '+')
    rooms = p.plan(0, 6, 5, 27, lower, floors={'o': 'light_gray_wool', 'c': 'smooth_stone'})
    rooms += p.plan(6, 6, 5, 27, upper, floors={'p': 'gray_wool', 'l': 'cyan_terracotta'})
    for x in range(14, 19):
        for z in range(39, 43):
            p.blocks.pop((x, 6, z), None)
    p.ustair(12, 39, [(0, 6)], 2, 7, tread='polished_andesite_stairs', deck='smooth_stone')
    for r in rooms:
        if r.kind != 'h':
            arch.furnish(p, r)
    for x in range(14, 19):
        for z in range(39, 43):
            p.set(x, 12, z, p.pal['ceil'])
    for x in range(5, 20):
        for z in range(27, 44):
            if x in (5, 19) or z in (27, 43):
                p.slab(x, 13, z, 'smooth_stone_slab')
    w = p.plan(0, 9, 46, 28, shell(15, 15, 'W'))[0]
    p.gate(46, 35, 'west', GATE, None, jig=False)
    for x in range(53, 59):
        for dy in (1, 2):
            if dy == 1 or x % 2:
                p.set(x, dy, 41, M + ('container_green' if x < 56 else 'container_blue'))
        p.no_furniture.add((x, 41))
    for z in range(30, 34):
        p.add(w, 'store_shelf', 59, z, 'west')
    for name, x, z, f in (('generator', 48, 30, 'south'), ('oil_drum', 50, 29, 'south'), ('oil_drum', 51, 29, 'south'), ('ammo_crate', 55, 29, 'south'),
                          ('jerry_can', 53, 29, 'south'), ('military_workbench', 57, 29, 'south'), ('corpse_soldier', 52, 38, 'north')):
        p.add(w, name, x, z, f)
    park(p, 'military_jeep', 51, 33, 'north')
    p.chest(59, 1, 37, 'west', LOOT)
    p.chest(47, 1, 41, 'east', LOOT)
    p.lights(w, step=5)
    p.litter(w, 5, ['debris', 'scattered_papers', 'shell_casings'])
    booth = parse('\n'.join(['##+##', '#ggg#', '+ggg+', 'Dggg+', '#ggg#', '##+##']))
    b = p.plan(0, 5, 37, 55, booth)[0]
    p.desk(b, 40, 57, 'west')
    p.add(b, 'radio_rack', 40, 59, 'north')
    p.add(b, 'corpse_guard', 39, 59, 'north')
    p.chest(40, 1, 56, 'west', LOOT)
    p.lights(b, step=3)
    for x in range(50, 55):
        for z in range(6, 11):
            if x in (50, 54) or z in (6, 10):
                for y in range(1, 20):
                    p.set(x, y, z, M + 'vent_duct' if y == 19 else 'terracotta' if (y // 4) % 2 else 'white_terracotta')
            p.no_furniture.add((x, z))
    for x, z in ((8, 8), (14, 11), (58, 48), (9, 22), (44, 6), (24, 6)):
        p.set(x, 1, z, M + 'vent_duct')
        p.set(x, 2, z, M + 'vent_duct')
        p.slab(x, 3, z, 'smooth_stone_slab')
        p.no_furniture.add((x, z))
    for k in range(46, 59):
        for x, z in ((k, 13), (k, 24)):
            if not 51 <= k <= 53 or z == 13:
                p.set(x, 1, z, 'iron_bars')
                p.set(x, 2, z, 'iron_bars')
    for x in (48, 51, 54):
        p.mod('generator', x, 1, 16, 'south')
        p.set(x, 2, 16, M + 'pipe_joint', facing='north')
        p.set(x, 1, 15, M + 'metal_panel')
    for x in range(49, 54):
        for z in (20, 21):
            for y in (1, 2):
                p.set(x, y, z, M + ('rusted_panel' if (x + y) % 3 == 0 else 'metal_panel'))
    p.pipe_run(3, (49, 20), (53, 20))
    for x, z in ((56, 16), (57, 16), (56, 20), (47, 20)):
        p.mod('oil_drum', x, 1, z, 'north')
    for x, z, f in ((5, 5, 'south'), (59, 5, 'south'), (5, 59, 'north'), (59, 59, 'north'), (40, 26, 'south'), (24, 38, 'north')):
        for y in range(1, 6):
            p.set(x, y, z, 'andesite_wall')
        p.mod('searchlight', x, 6, z, f, lit='true' if p.chance(0.5) else 'false')
        p.no_furniture.add((x, z))
    park(p, 'military_truck', 27, 45, 'east')
    park(p, 'hatchback_stripped', 7, 49, 'north')
    park(p, 'sedan_burnt', 11, 49, 'north')
    park(p, 'offroad_tan', 19, 49, 'north')
    park(p, 'suv_black_burnt', 15, 55, 'north')
    park(p, 'sedan_crashed', 38, 49, 'south')
    for x0, z0, color in ((46, 46, 'container_green'), (52, 46, 'container_orange'), (49, 50, 'container_gray')):
        for x in range(x0, x0 + 5):
            for z in (z0, z0 + 1):
                for y in (1, 2):
                    if y == 1 or color != 'container_gray':
                        p.set(x, y, z, M + ('container_door' if x == x0 else color))
                p.no_furniture.add((x, z))
    for name, x, z, f in (('concrete_barrier', 28, 59, 'north'), ('concrete_barrier', 27, 59, 'north'), ('concrete_barrier', 36, 59, 'north'), ('czech_hedgehog', 31, 57, 'north'),
                          ('czech_hedgehog', 34, 54, 'north'), ('sandbag', 24, 57, 'north'), ('sandbag', 25, 57, 'north'), ('sandbag', 26, 57, 'north'),
                          ('corpse_soldier', 30, 50, 'east'), ('corpse_irradiated', 34, 42, 'north'), ('waste_drum', 39, 38, 'north'), ('waste_drum', 40, 38, 'north'),
                          ('hazard_barrel', 40, 39, 'north'), ('traffic_cone', 30, 44, 'north'), ('traffic_cone', 34, 47, 'north'), ('corpse_irradiated', 25, 24, 'east')):
        if p.get(x, 1, z) is None and (x, z) not in p.no_furniture and full(p.get(x, 0, z)):
            p.mod(name, x, 1, z, f)
            p.no_furniture.add((x, z))
    p.mount('banner_quarantine', 41, 2, 24, 'south')
    for x in range(20, 45):
        for z in range(11, 24):
            if x in (20, 44) or z in (11, 23):
                p.slab(x, 8, z, 'smooth_stone_slab')
    p.entry = (32, 1, 60)
    p.vertical(OX, 0, OZ, 'down', pool('silo'), priority=1)
    p.grow(0.2)
    report = p.deliver()
    p.nbt[(OX, 0, OZ)]['final_state'] = 'minecraft:' + p.pal['floor']
    Struct.save(p, os.path.join(DATA, 'structure', p.path + '.nbt'))
    p2 = PIECES['surface']
    return report


def write_pools():
    base = os.path.join(DATA, 'worldgen/template_pool', ROOT.rstrip('/'))
    pools = {'start': ('minecraft:empty', [('surface', 1)]), 'silo': ('minecraft:empty', [('silo', 1)]), 'boss_hall': ('minecraft:empty', [('boss_hall', 1)]),
             'l3/approach': ('minecraft:empty', [('l3/approach', 1)])}
    for lv in (1, 2, 3):
        k = 'l%d/' % lv
        pools[k + 'main'] = (pool(k + 'main_ends'), [(k + 'main_0', 3), (k + 'main_1', 3), (k + 'main_2', 3), (k + 'main_cross', 1)])
        pools[k + 'corridors'] = (pool(k + 'corridor_ends'), [(k + 'corridor_0', 4), (k + 'corridor_1', 3), (k + 'corridor_2', 2), (k + 'corridor_3', 2), (k + 'corner', 2), (k + 'tee', 1)])
        pools[k + 'rooms'] = (pool(k + 'door_fill'), [(k + n, w) for n, w in ROOMS[lv]])
        pools[k + 'halls'] = (pool(k + 'gate_fill'), [(k + n, w) for n, w in HALLS[lv]])
        pools[k + 'door_fill'] = ('minecraft:empty', [(k + n, w * 2) for n, w in ROOMS[lv]] + [(k + 'door_end', 1)])
        pools[k + 'gate_fill'] = ('minecraft:empty', [(k + n, w * 2) for n, w in HALLS[lv]] + [(k + 'gate_end', 1)])
        for end in ('main_end', 'corridor_end'):
            pools[k + end + 's'] = ('minecraft:empty', [(k + end, 1)])
    for key, (fallback, elements) in pools.items():
        path = os.path.join(base, key + '.json')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        json.dump({'fallback': fallback, 'elements': [{'weight': w, 'element': {'element_type': 'minecraft:single_pool_element', 'location': pool(n),
                   'processors': 'minecraft:empty', 'projection': 'rigid'}} for n, w in elements]}, open(path, 'w'), indent=2)
    return pools


FACE = ['north', 'east', 'south', 'west']
OFF = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}
REV = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east', 'up': 'down', 'down': 'up'}


def turned(piece, turns):
    sx, sy, sz = piece.size
    out = []
    for x, y, z, front, kind, target, priority in piece.jigs:
        nx, nz, w, d, f = x, z, sx, sz, front
        for _ in range(turns):
            nx, nz = d - 1 - nz, nx
            w, d = d, w
            if f in FACE:
                f = FACE[(FACE.index(f) + 1) % 4]
        out.append((nx, y, nz, f, kind, target, priority))
    return out, ((sx, sy, sz) if turns % 2 == 0 else (sz, sy, sx))


def simulate(pools, seed, depth, reach):
    rng = random.Random(seed)
    start = PIECES['surface']
    jigs, size = turned(start, 0)
    cx, cz = size[0] // 2, size[2] // 2
    boxes = [((0, 0, 0), size)]
    placed = [('surface', (0, 0, 0), size)]
    queue = [(0, 0, 0, jigs, (0, 0, 0), 'surface')]
    order = 0
    open_ends = 0
    while queue:
        queue.sort(key=lambda q: (-q[0], q[1]))
        prio, _, d, jigs, pos, name = queue.pop(0)
        for x, y, z, front, kind, target, priority in sorted(jigs, key=lambda j: -j[6]):
            if not target:
                continue
            key = target.split(ROOT)[1]
            fallback, elements = pools[key]
            cands = []
            if d < depth:
                bag = [n for n, w in elements for _ in range(w)]
                rng.shuffle(bag)
                for n in bag:
                    if n not in cands:
                        cands.append(n)
            if fallback != 'minecraft:empty':
                bag = [n for n, w in pools[fallback.split(ROOT)[1]][1] for _ in range(w)]
                rng.shuffle(bag)
                for n in bag:
                    if n not in cands or n.endswith('_end'):
                        cands.append(n)
            ox, oy, oz = OFF[front]
            tx, ty, tz = pos[0] + x + ox, pos[1] + y + oy, pos[2] + z + oz
            done = False
            for n in cands:
                for t in rng.sample([0, 1, 2, 3], 4) if front in FACE else [0]:
                    rj, rs = turned(PIECES[n], t)
                    for k, (kx, ky, kz, kf, kkind, ktarget, kp) in enumerate(rj):
                        if kkind != kind or kf != REV[front]:
                            continue
                        b0 = (tx - kx, ty - ky, tz - kz)
                        b1 = (b0[0] + rs[0], b0[1] + rs[1], b0[2] + rs[2])
                        if any(not (b1[0] <= a[0] or b0[0] >= a[0] + q[0] or b1[1] <= a[1] or b0[1] >= a[1] + q[1] or b1[2] <= a[2] or b0[2] >= a[2] + q[2]) for a, q in boxes):
                            continue
                        if b0[0] < cx - reach or b0[2] < cz - reach or b1[0] > cx + reach + 1 or b1[2] > cz + reach + 1:
                            continue
                        boxes.append((b0, rs))
                        placed.append((n, b0, rs))
                        order += 1
                        queue.append((priority, order, d + 1, [j for i, j in enumerate(rj) if i != k], b0, n))
                        done = True
                        break
                    if done:
                        break
                if done:
                    break
            if not done:
                open_ends += 1
    return placed, open_ends


def report(pools, depth, reach, seeds=(1, 2, 3, 4, 5, 6)):
    for seed in seeds:
        placed, open_ends = simulate(pools, seed, depth, reach)
        names = [n for n, _, _ in placed]
        kinds = {}
        for lv in (1, 2, 3):
            rooms = [n for n in names if n.startswith('l%d/' % lv) and not any(t in n for t in ('main', 'corridor', 'corner', 'tee', '_end', 'approach'))]
            kinds[lv] = (sum(1 for n in names if n.startswith('l%d/' % lv)), len(rooms), len(set(rooms)))
        xs = [b[0] for _, b, s in placed] + [b[0] + s[0] for _, b, s in placed]
        zs = [b[2] for _, b, s in placed] + [b[2] + s[2] for _, b, s in placed]
        ys = [b[1] for _, b, s in placed]
        cat = {'ana koridor': sum('main' in n and 'end' not in n for n in names), 'koridor': sum(any(t in n for t in ('corridor_', 'corner', 'tee')) and 'end' not in n for n in names),
               'tapa': sum('_end' in n for n in names)}
        print('   ', cat)
        print('seed %d pieces %3d  L1 %s L2 %s L3 %s (parca, oda, farkli oda)  boss %s  kutu %dx%d derinlik %d  kapanmayan uc %d' % (
            seed, len(placed), kinds[1], kinds[2], kinds[3], 'boss_hall' in names, max(xs) - min(xs), max(zs) - min(zs), -min(ys), open_ends))


if __name__ == '__main__':
    for sub in ('structure', 'worldgen/template_pool'):
        for name in ('nuclear', 'sample_nuclear'):
            shutil.rmtree(os.path.join(DATA, sub, name), ignore_errors=True)
    level1()
    level2()
    level3()
    approach()
    boss_hall()
    silo()
    surface()
    pools = write_pools()
    print('pieces', len(PIECES))
    for depth, reach in ((5, 100), (6, 100)):
        print('depth', depth, 'reach', reach)
        report(pools, depth, reach, seeds=(1, 2, 3, 4))
