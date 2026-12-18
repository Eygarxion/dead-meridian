import collections
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'audit'))
from city_lib import PLANTS, Plot, blast, interior_decay, shatter, vines
from kit import DATA, HORIZ, OPP, STEP, Struct, full
import decor
import shapes

SOLID = '#+=A'
TALL = {'locker', 'fridge', 'wardrobe', 'server_rack', 'store_shelf', 'radio_rack', 'fuel_pump', 'fuel_pump_broken'}
LOW_OK = {'sofa', 'armchair', 'wooden_bench', 'metal_bench', 'kitchen_counter', 'trash_bin', 'lcd_tv', 'broken_lcd_tv'}
LYING = ['corpse_bitten', 'corpse_legless', 'corpse_torso', 'corpse_skeleton', 'body_bag', 'corpse_axe', 'corpse_patient']
SITTING = ['corpse_sitting']
LITTER = ['scattered_papers', 'scattered_papers', 'broken_glass', 'debris', 'blood_pool', 'shell_casings', 'dead_leaves']


class Grid:
    def __init__(self, w, d, fill='.'):
        self.w, self.d = w, d
        self.rows = [[fill] * w for _ in range(d)]

    def fill(self, c0, r0, c1, r1, ch):
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                self.rows[r][c] = ch
        return self

    def h(self, r, c0, c1, ch='#'):
        return self.fill(c0, r, c1, r, ch)

    def v(self, c, r0, r1, ch='#'):
        return self.fill(c, r0, c, r1, ch)

    def put(self, ch, *cells):
        for c, r in cells:
            self.rows[r][c] = ch
        return self

    def text(self):
        return '\n'.join(''.join(row) for row in self.rows)


class Room:
    def __init__(self, kind, y, h, cells):
        self.kind, self.y, self.h, self.cells = kind, y, h, cells
        self.clear = set()
        self.doors = 0
        self.gates = []


class Site(Plot):
    def __init__(self, path, sx, sy, sz, seed):
        super().__init__(path, sx, sy, sz, seed)
        self.rooms = []
        self.levels = {}
        self.entry = None
        self.bodies = {}
        self.loot = 'deadmeridian:chests/city'

    def storey(self, y, h, x0, z0, grid, wall='white_concrete', floor='smooth_stone', glass='glass_pane', door='spruce_door', rail='oak_fence', floors=None):
        cells = {}
        for r, row in enumerate(grid.rows):
            for c, ch in enumerate(row):
                cells[(x0 + c, z0 + r)] = ch
        self.levels[y] = (h, cells)
        for (x, z), ch in cells.items():
            if ch == '_':
                continue
            self.set(x, y, z, (floors or {}).get(ch, floor))
            if ch == '#':
                for dy in range(1, h):
                    self.set(x, y + dy, z, wall)
            elif ch == '+':
                for dy in range(1, h):
                    self.set(x, y + dy, z, glass if dy <= 3 else wall)
            elif ch == '=':
                self.set(x, y + 1, z, rail)
            elif ch == 'A':
                for dy in range(1, h):
                    self.set(x, y + dy, z, 'polished_deepslate' if dy <= 2 else wall)
            elif ch in 'DO':
                top = 3 if ch == 'D' else min(4, h)
                for dy in range(top, h):
                    self.set(x, y + dy, z, wall)
                if ch == 'D':
                    side = cells.get((x - 1, z), '#') in SOLID and cells.get((x + 1, z), '#') in SOLID
                    self.door(x, y + 1, z, 'south' if side else 'east', open_=self.chance(0.45), block=door)
            if ch in SOLID or ch in 'DO':
                self.no_furniture.add((x, z))
        seen = set()
        made = []
        for start, ch in cells.items():
            if start in seen or not ch.isalpha() or ch in 'DOA':
                continue
            group = {start}
            stack = [start]
            while stack:
                x, z = stack.pop()
                for dx, dz in STEP.values():
                    n = (x + dx, z + dz)
                    if n not in group and cells.get(n) == ch:
                        group.add(n)
                        stack.append(n)
            seen |= group
            room = Room(ch, y, h, group)
            made.append(room)
        owner = {cell: room for room in made for cell in room.cells}
        for (x, z), ch in cells.items():
            if ch in 'DO':
                for dx, dz in STEP.values():
                    room = owner.get((x + dx, z + dz))
                    if room:
                        room.doors += 1
                        room.gates.append((x, z))
                        room.clear.add((x + dx, z + dz))
                        if (x + 2 * dx, z + 2 * dz) in room.cells:
                            room.clear.add((x + 2 * dx, z + 2 * dz))
        for a, ra in owner.items():
            for dx, dz in STEP.values():
                rb = owner.get((a[0] + dx, a[1] + dz))
                if rb is not None and rb is not ra:
                    ra.doors += 1
                    ra.clear.add(a)
        for room in made:
            self.no_furniture |= room.clear
        self.rooms += made
        return made

    def skin(self, box, y, h, frame, glass, band, style='punched', private='tHw', solid='', blind=()):
        hgt, cells = self.levels[y]
        owner = {cell: room for room in self.rooms if room.y == y for cell in room.cells}
        x0, z0, x1, z1 = box
        sides = {'north': [((x, z0), (x, z0 + 1)) for x in range(x0, x1 + 1)], 'south': [((x, z1), (x, z1 - 1)) for x in range(x0, x1 + 1)],
                 'west': [((x0, z), (x0 + 1, z)) for z in range(z0, z1 + 1)], 'east': [((x1, z), (x1 - 1, z)) for z in range(z0, z1 + 1)]}
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if x in (x0, x1) or z in (z0, z1):
                    self.set(x, y, z, band)
        for side, line in sides.items():
            keys = [owner.get(inner) for _, inner in line]
            i = 0
            while i < len(line):
                j = i
                while j + 1 < len(line) and keys[j + 1] is keys[i]:
                    j += 1
                n = j - i + 1
                for k in range(i, j + 1):
                    (x, z), _ = line[k]
                    room = keys[i]
                    m = min(k - i, j - k)
                    hidden = room is None or room.kind in solid or side in blind
                    step = 4 if style == 'curtain' else 3
                    window = not hidden and n >= 3 and m > 0 and m % step != 0
                    for dy in range(1, h):
                        block = frame
                        if window and room.kind in private:
                            block = 'white_stained_glass_pane' if dy == h - 2 and m == 1 else frame
                        elif window and style == 'curtain':
                            block = glass if dy <= h - 2 else frame
                        elif window:
                            block = glass if 2 <= dy <= min(h - 2, 4) else frame
                        self.set(x, y + dy, z, block)
                i = j + 1

    def ustair(self, x0, z0, levels, lane, length, tread='stone_brick_stairs', deck='smooth_stone'):
        x1, z1 = x0 + length - 1, z0 + 2 * lane - 1
        zone = {(x, z) for x in range(x0 - 1, x1 + 2) for z in range(z0 - 1, z1 + 2)}
        self.no_furniture |= zone
        self.spare |= zone
        for y, h in levels[1:]:
            for x in range(x0 + 2, x1 + 1):
                for z in range(z0, z1 + 1):
                    self.set(x, y, z, None)
        for k, (y, h) in enumerate(levels):
            if h % 2 or h < (4 if k == len(levels) - 1 else 6):
                raise ValueError('stair storey height %d leaves no headroom' % h)
            up = h // 2
            for z in range(z0, z1 + 1):
                for x in ((x0, x0 + 1) if y else range(x0, x1 + 1)):
                    self.set(x, y, z, deck)
                for x in range(x0 + 2 + up, x1 + 1):
                    self.set(x, y + up, z, deck)
            for i in range(up):
                for z in range(z0, z0 + lane):
                    self.set(x0 + 2 + i, y + i, z, deck)
                    self.stairs(x0 + 2 + i, y + 1 + i, z, 'east', block=tread)
                for z in range(z0 + lane, z1 + 1):
                    self.set(x0 + 1 + up - i, y + up + i, z, deck)
                    self.stairs(x0 + 1 + up - i, y + up + 1 + i, z, 'west', block=tread)
            self.lamp(x0, y + h - 1, z0, flicker=self.chance(0.4))
        top = levels[-1][0] + levels[-1][1]
        for z in range(z0, z1 + 1):
            for x in (x0, x0 + 1):
                self.set(x, top, z, deck)
        return top

    def flight(self, x, z, y, h, toward, width=2, tread='oak_stairs', deck='oak_planks'):
        dx, dz = STEP[toward]
        sx, sz = (0, 1) if dx else (1, 0)
        for i in range(h):
            for w in range(width):
                cx, cz = x + dx * i + sx * w, z + dz * i + sz * w
                self.set(cx, y + i, cz, deck)
                self.stairs(cx, y + 1 + i, cz, toward, block=tread)
                self.no_furniture.add((cx, cz))
                self.spare.add((cx, cz))
        for w in range(width):
            for k in (-1, h):
                self.no_furniture.add((x + dx * k + sx * w, z + dz * k + sz * w))

    def taken(self, room, x, z):
        return self.get(x, room.y + 1, z) is not None

    def open_after(self, room, extra):
        free = {c for c in room.cells if c not in extra and not self.taken(room, *c)}
        if not free:
            return False
        starts = [c for c in room.clear if c in free]
        if not starts:
            return False
        seen = {starts[0]}
        stack = [starts[0]]
        while stack:
            x, z = stack.pop()
            for dx, dz in STEP.values():
                n = (x + dx, z + dz)
                if n in free and n not in seen:
                    seen.add(n)
                    stack.append(n)
        return len(seen) == len(free)

    def fits(self, room, cells):
        for c in cells:
            if c not in room.cells or c in room.clear or c in self.no_furniture or self.taken(room, *c) or not full(self.get(c[0], room.y, c[1])):
                return False
        return self.open_after(room, set(cells))

    def item(self, room, name, x, z, facing='north', dy=1, **props):
        y = room.y + dy
        if name == 'chest':
            self.chest(x, y, z, facing, self.loot)
        elif name in PLANTS or name == 'bookshelf':
            if name == 'bookshelf':
                for k in range(3):
                    self.set(x, y + k, z, 'bookshelf')
            else:
                self.set(x, y, z, name)
        elif name in TALL:
            self.tall(name, x, y, z, facing)
            self.keep.add((x, y + 1, z))
        else:
            self.mod(name, x, y, z, facing, **props)
        self.keep.add((x, y, z))

    def ring(self, room, solid_back=False):
        out = []
        for x, z in sorted(room.cells):
            for d, (dx, dz) in STEP.items():
                back = (x + dx, z + dz)
                if back in room.cells:
                    continue
                name = self.get(back[0], room.y + 1, back[1])
                eye = self.get(back[0], room.y + 2, back[1])
                if name is None or not (full(name) or name.endswith('pane')):
                    continue
                if solid_back and not (full(name) and full(eye)):
                    continue
                out.append((x, z, OPP[d]))
        return out

    def wall_run(self, room, items, rate=0.8, limit=99):
        placed = 0
        slots = self.ring(room)
        solid = {(x, z, f) for x, z, f in self.ring(room, solid_back=True)}
        k = self.R.randint(0, len(items) - 1)
        for x, z, f in slots:
            name = items[k % len(items)]
            k += 1
            if name is None or placed >= limit or not self.chance(rate) or name == 'chest' and not self.chance(0.4):
                continue
            if name not in LOW_OK and name not in PLANTS and (x, z, f) not in solid:
                continue
            if name in TALL or name == 'bookshelf' or name == 'vending_machine':
                if self.get(x, room.y + 2, z) is not None or self.get(x, room.y + 3, z) is not None and name == 'bookshelf':
                    continue
            if self.fits(room, [(x, z)]):
                self.item(room, name, x, z, f)
                placed += 1
        return placed

    def station(self, room, x, z, facing, table='metal_table', chair='office_chair', screen=0.7):
        dx, dz = STEP[facing]
        if not self.fits(room, [(x, z), (x + dx, z + dz)]):
            return False
        self.item(room, table, x, z)
        if self.chance(screen):
            self.item(room, 'computer_monitor', x, z, facing, dy=2, lit='false')
        elif self.chance(0.5):
            self.item(room, 'scattered_papers', x, z, self.R.choice(HORIZ), dy=2)
        if self.chance(0.9):
            self.item(room, chair, x + dx, z + dz, OPP[facing])
        return True

    def bounds(self, room):
        xs = [c[0] for c in room.cells]
        zs = [c[1] for c in room.cells]
        return min(xs), min(zs), max(xs), max(zs)

    def lights(self, room, step=5):
        x0, z0, x1, z1 = self.bounds(room)
        y = room.y + room.h - 1
        for x in range(x0 + 1, x1 + 1, step):
            for z in range(z0 + 1, z1 + 1, step):
                if (x, z) in room.cells and self.get(x, y, z) is None and full(self.get(x, y + 1, z)) and self.chance(0.8):
                    self.lamp(x, y, z, flicker=self.chance(0.4))

    def mess(self, room, papers=3, blood=1, bodies=1):
        cells = sorted(room.cells)
        for _ in range(papers + blood):
            x, z = self.R.choice(cells)
            if not self.taken(room, x, z) and full(self.get(x, room.y, z)) and (x, z) not in self.no_furniture:
                self.mod(self.R.choice(LITTER), x, room.y + 1, z, self.R.choice(HORIZ))
        if not bodies or not self.chance(0.3):
            return
        pool = [n for n in LYING + SITTING if self.bodies.get(n, 0) < 2]
        if not pool:
            return
        name = self.R.choice(pool)
        if name in SITTING:
            seats = self.ring(room, solid_back=True)
            self.R.shuffle(seats)
            for x, z, f in seats:
                if self.get(x, room.y + 2, z) is None and self.fits(room, [(x, z)]):
                    self.item(room, name, x, z, f)
                    self.bodies[name] = self.bodies.get(name, 0) + 1
                    break
        else:
            x, z = self.R.choice(cells)
            if self.fits(room, [(x, z), (x, z - 1)]):
                self.item(room, name, x, z, 'north')
                self.bodies[name] = self.bodies.get(name, 0) + 1

    def mount(self, name, x, y, z, facing):
        from kit import footprint
        bx, bz = STEP[OPP[facing]]
        cells = self.cells(x, y, z, facing, footprint(name) or [(0, 0, 0)])
        for cx, cy, cz in cells:
            if self.get(cx, cy, cz) is not None or not full(self.get(cx + bx, cy, cz + bz)):
                return False
        self.mod(name, x, y, z, facing)
        self.keep.add((x, y, z))
        return True

    def check(self):
        import player
        blocks = {k: v for k, v in self.blocks.items() if v[0] != 'air'}
        seen, jumps = player.explore(blocks, self.entry)
        reached = collections.defaultdict(set)
        for x, z, h in seen:
            reached[(x, z)].add(h)
        bad = []
        for room in self.rooms:
            hit = sum(1 for c in room.cells if any(room.y + 1 <= h <= room.y + 1.5 for h in reached.get(c, ())))
            if room.doors == 0:
                bad.append(('no door', room.kind, room.y, self.bounds(room)))
            elif hit == 0:
                bad.append(('unreachable', room.kind, room.y, self.bounds(room)))
        tall = {}
        for room in self.rooms:
            tall.setdefault(room.y, room.h - 1)
        return {'rooms': len(self.rooms), 'bad': bad, 'connections': len(shapes.audit(blocks)),
                'decor': collections.Counter((n, w) for _, n, w, _, _ in decor.problems(blocks)).most_common(6), 'clear_height': tall}

    def deliver(self):
        self.validate(verbose=False)
        self.finish(verbose=False)
        report = self.check()
        Struct.save(self, os.path.join(DATA, 'structure', self.path + '.nbt'))
        return report


def furnish(p, room):
    kind = room.kind
    x0, z0, x1, z1 = p.bounds(room)
    plant = p.R.choice(PLANTS)
    if kind == 'o':
        for z in range(z0 + 2, z1 - 1, 4):
            for x in range(x0 + 2, x1 - 1, 3):
                if p.chance(0.85):
                    p.station(room, x, z, 'north')
                    p.station(room, x, z + 1, 'south')
        p.wall_run(room, ['filing_cabinet', None, None, plant, None, None, None, 'trash_bin', None, None], rate=0.7)
    elif kind in 'pe':
        seats = [s for s in p.ring(room, solid_back=True)]
        p.R.shuffle(seats)
        for x, z, f in seats:
            dx, dz = STEP[f]
            if p.fits(room, [(x, z), (x + dx, z + dz)]):
                p.item(room, 'office_chair', x, z, f)
                p.item(room, 'wooden_table', x + dx, z + dz)
                p.item(room, 'computer_monitor', x + dx, z + dz, OPP[f], dy=2, lit='false')
                break
        p.wall_run(room, ['filing_cabinet', 'bookshelf', None, plant, None, 'armchair', None] + (['sofa', 'sofa', None, 'fridge', 'chest'] if kind == 'e' else []), rate=0.75)
    elif kind == 'm':
        along_x = x1 - x0 >= z1 - z0
        if along_x:
            cz = (z0 + z1) // 2
            for x in range(x0 + 2, x1 - 1):
                if p.fits(room, [(x, cz)]):
                    p.item(room, 'wooden_table', x, cz)
            for x in range(x0 + 2, x1 - 1):
                for z, f in ((cz - 1, 'south'), (cz + 1, 'north')):
                    if p.get(x, room.y + 1, cz) == 'deadmeridian:wooden_table' and p.fits(room, [(x, z)]) and p.chance(0.85):
                        p.item(room, 'office_chair', x, z, f)
        else:
            cx = (x0 + x1) // 2
            for z in range(z0 + 2, z1 - 1):
                if p.fits(room, [(cx, z)]):
                    p.item(room, 'wooden_table', cx, z)
            for z in range(z0 + 2, z1 - 1):
                for x, f in ((cx - 1, 'east'), (cx + 1, 'west')):
                    if p.get(cx, room.y + 1, z) == 'deadmeridian:wooden_table' and p.fits(room, [(x, z)]) and p.chance(0.85):
                        p.item(room, 'office_chair', x, z, f)
        p.wall_run(room, [plant, None, None, None, 'lcd_tv', None, None, None], rate=0.8)
    elif kind in 'kK':
        p.wall_run(room, ['fridge', 'kitchen_counter', 'stove', 'kitchen_sink', 'kitchen_counter'] + ([None, 'vending_machine', None, 'trash_bin', None, None] if kind == 'k' else [None, None]), rate=0.95, limit=12 if kind == 'k' else 5)
        for z in range(z0 + 3, z1 - 1, 3):
            for x in range(x0 + 3, x1 - 2, 4):
                if p.fits(room, [(x, z), (x - 1, z), (x + 1, z)]):
                    p.item(room, 'wooden_table', x, z)
                    p.item(room, 'wooden_chair', x - 1, z, 'east')
                    p.item(room, 'wooden_chair', x + 1, z, 'west')
                    if kind == 'K':
                        break
    elif kind == 'S':
        for x in range(x0 + 3, x1 - 1, 3):
            for z in range(z0 + 2, z1 - 4):
                if p.get(x, room.y + 2, z) is None and p.fits(room, [(x, z)]) and p.chance(0.85):
                    p.item(room, 'store_shelf', x, z, 'east' if (x - x0) % 6 else 'west')
        p.wall_run(room, ['store_shelf', 'store_shelf', None, 'fridge', None, 'vending_machine', None, 'trash_bin', None, None], rate=0.7)
    elif kind == 'd':
        for z in range(z0 + 2, z1 - 1, 3):
            for x in (x0 + 2, x1 - 2):
                if p.fits(room, [(x, z), (x, z - 1), (x, z + 1)]):
                    p.item(room, 'wooden_table', x, z)
                    p.item(room, 'wooden_bench', x, z - 1, 'south')
                    p.item(room, 'wooden_bench', x, z + 1, 'north')
        p.wall_run(room, [plant, None, None, None, 'vending_machine', None, None, None, 'trash_bin', None, None, None], rate=0.7)
    elif kind == 'j':
        p.wall_run(room, ['metal_bench', 'steel_toilet'], rate=1.0, limit=2)
    elif kind == 'v':
        for z in range(z0 + 2, z1, 3):
            for x in range(x0 + 1, x1):
                if p.get(x, room.y + 2, z) is None and p.fits(room, [(x, z)]) and p.chance(0.9):
                    p.item(room, 'server_rack', x, z, 'south')
        p.wall_run(room, ['control_panel', None, None, 'locker', None, None], rate=0.7, limit=4)
    elif kind == 'a':
        for x in range(x0 + 2, x1 - 1, 3):
            for z in range(z0 + 2, z1 - 1):
                if p.get(x, room.y + 2, z) is None and p.fits(room, [(x, z)]) and p.chance(0.9):
                    p.item(room, 'filing_cabinet' if (x // 3) % 2 else 'bookshelf', x, z, 'east')
        p.wall_run(room, ['filing_cabinet', 'filing_cabinet', None, None, 'trash_bin', None], rate=0.6)
    elif kind in 'lL':
        p.wall_run(room, ['sofa', 'sofa', None, plant, None, 'armchair', None, 'bookshelf' if kind == 'L' else 'vending_machine', None, 'lcd_tv', None, None], rate=0.85)
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        if p.fits(room, [(cx, cz)]):
            p.item(room, 'wooden_table', cx, cz)
    elif kind in 'cC':
        p.wall_run(room, [plant] + [None] * 7 + ['trash_bin'] + [None] * 9, rate=0.6)
    elif kind == 'w':
        p.wall_run(room, ['kitchen_sink', None], rate=1.0, limit=3)
    elif kind == 't':
        gate = room.gates[0] if room.gates else min(room.cells)
        x, z = max(sorted(room.cells), key=lambda c: abs(c[0] - gate[0]) + abs(c[1] - gate[1]))
        f = 'south' if gate[1] > z else 'north' if gate[1] < z else 'east' if gate[0] > x else 'west'
        if full(p.get(x, room.y, z)) and not p.taken(room, x, z) and len(room.cells) > 1:
            p.item(room, 'toilet', x, z, f)
    elif kind == 'H':
        slots = [s for s in p.ring(room, solid_back=True) if (s[0], s[1]) not in room.clear]
        used = 0
        for name in ('toilet', 'kitchen_sink', 'wardrobe'):
            for x, z, f in slots:
                if p.fits(room, [(x, z)]) and (name != 'wardrobe' or p.get(x, room.y + 2, z) is None):
                    p.item(room, name, x, z, f)
                    used += 1
                    break
    elif kind == 'B':
        for x, z, f in p.ring(room, solid_back=False):
            dx, dz = STEP[f]
            if p.fits(room, [(x, z), (x + dx, z + dz)]):
                bed = p.R.choice(['red_bed', 'blue_bed', 'white_bed', 'green_bed', 'yellow_bed'])
                p.set(x, room.y + 1, z, bed, facing=OPP[f], part='head', occupied='false')
                p.set(x + dx, room.y + 1, z + dz, bed, facing=OPP[f], part='foot', occupied='false')
                p.keep |= {(x, room.y + 1, z), (x + dx, room.y + 1, z + dz)}
                break
        p.wall_run(room, ['wardrobe', None, None, plant, None, 'bookshelf', None, 'chest', None], rate=0.8, limit=4)
    elif kind in 'sU':
        p.wall_run(room, ['locker', 'locker', None, 'store_shelf', None, 'chest', None, 'trash_bin', None], rate=0.85)
    elif kind == 'x':
        for z in range(z0 + 2, z1 - 1, 4):
            for x in range(x0 + 2, x1 - 1, 4):
                if p.fits(room, [(x, z)]):
                    p.item(room, p.R.choice(['generator', 'ac_unit', 'ac_unit']), x, z, 'south')
        p.wall_run(room, ['control_panel', None, 'locker', None, 'chest', 'radio_rack', None, None], rate=0.7)
    elif kind == 'G':
        p.wall_run(room, ['locker', None, 'chest', None, None, 'store_shelf', None], rate=0.8, limit=4)
    if kind not in 'tHw':
        p.lights(room)
        p.mess(room, papers=2 if kind in 'opeam' else 1, blood=1, bodies=1 if len(room.cells) > 20 and p.chance(0.6) else 0)
    elif kind != 't':
        p.lights(room, step=4)


def ruin(p, top, boxes, bursts, glass=0.4):
    for _ in range(bursts):
        x0, z0, x1, z1, y0, y1 = p.R.choice(boxes)
        side = p.R.choice(['south', 'east', 'west'])
        if side == 'south':
            x, z = p.R.randint(x0 + 4, x1 - 4), z1
        else:
            x, z = (x1 if side == 'east' else x0), p.R.randint((z0 + z1) // 2, z1 - 4)
        blast(p, x, p.R.randint(y0 + 3, y1 - 2), z, p.R.uniform(2.2, 3.2), rubble=0.0)
    shatter(p, glass)
    interior_decay(p, 1, 1, 1, p.size[0] - 2, top, p.size[2] - 2)
    vines(p, 0.03, longest=9)
