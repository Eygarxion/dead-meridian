import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import kit
from arch import Grid, Site
from city_lib import DEBRIS_SLABS, GLASS, car
from kit import BUILDINGS_DATA, COLORS, HORIZ, OPP, PREV, STEP, Struct, full

SX, SY, SZ = 34, 20, 34
TALLS = {'fridge', 'wardrobe', 'locker', 'store_shelf'}
WALLISH = '#%!-DO'

COLORS.update({
    'bricks': (151, 98, 83), 'stripped_spruce_log': (116, 90, 52), 'spruce_fence': (114, 84, 48), 'oak_planks': (162, 130, 78), 'oak_fence': (162, 130, 78),
    'stripped_oak_wood': (177, 144, 86), 'spruce_wood': (58, 37, 16), 'dark_oak_planks': (66, 43, 20), 'oak_door': (162, 130, 78), 'polished_blackstone_bricks': (48, 42, 49),
    'charcoal': (30, 28, 28), 'black_terracotta': (37, 22, 16), 'smooth_quartz_stairs': (235, 229, 222), 'gray_stained_glass_pane': (70, 75, 80), 'stone_slab': (125, 125, 125),
    'deepslate_tiles': (54, 54, 58), 'packed_mud': (142, 106, 79), 'farmland': (110, 70, 40), 'chiseled_bookshelf': (170, 140, 90), 'brick_slab': (151, 98, 83),
    'brick_wall': (151, 98, 83), 'spruce_trapdoor': (110, 80, 50), 'dark_oak_wood': (60, 46, 26), 'oak_slab': (162, 130, 78), 'gray_carpet': (62, 68, 71), 'red_carpet': (160, 39, 34),
    'blue_carpet': (53, 57, 157), 'green_carpet': (84, 109, 27), 'orange_carpet': (240, 118, 19), 'deadmeridian:lcd_tv': (20, 20, 24), 'deadmeridian:dead_leaves': (120, 84, 44),
    'deadmeridian:armchair': (120, 70, 60), 'deadmeridian:wooden_table': (140, 100, 60), 'deadmeridian:wooden_chair': (140, 100, 60), 'deadmeridian:suitcase': (120, 60, 40),
    'deadmeridian:mailbox': (60, 80, 140), 'deadmeridian:grow_bed': (110, 76, 46), 'polished_diorite': (192, 193, 194), 'stone_brick_wall': (122, 121, 122), 'light_gray_terracotta': (135, 106, 97),
    'cut_copper': (190, 110, 80), 'mud_bricks': (137, 103, 79), 'oak_wood': (110, 85, 50), 'dark_oak_log': (60, 46, 26), 'potted_fern': (90, 130, 50)})


class Home(Site):
    def __init__(self, name, seed):
        super().__init__('house/' + name, SX, SY, SZ, seed)
        self.loot = 'deadmeridian:chests/house'
        self.mask = set()
        self.outer = []
        self.windows = []
        self.boards = []
        self.chests = 0

    def plan(self, y, h, x0, z0, rows, ext, inner='white_terracotta', floor='oak_planks', floors=None, glass='glass_pane', front='dark_oak_door', door='oak_door', band=None, rail='oak_fence'):
        w = max(len(r) for r in rows)
        rows = [r.ljust(w) for r in rows]
        g = Grid(w, len(rows), '_')
        chars = {}
        for r, row in enumerate(rows):
            for c, ch in enumerate(row):
                chars[(x0 + c, z0 + r)] = ch
                g.rows[r][c] = {' ': '_', '%': '#', '!': '#', '-': '#'}.get(ch, ch)
        for (x, z), ch in chars.items():
            if ch == '_':
                for dy in range(1):
                    self.set(x, y, z, None)
        made = self.storey(y, h, x0, z0, g, wall=inner, floor=floor, door=door, floors=floors, rail=rail)
        walls = []
        for (x, z), ch in chars.items():
            if ch != ' ':
                self.mask.add((x, z))
            if ch not in WALLISH:
                continue
            out = [(dx, dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1) if (dx or dz) and chars.get((x + dx, z + dz), ' ') == ' ']
            if not out:
                continue
            walls.append((x, z))
            self.set(x, y, z, band or (ext(x, 0, z) if callable(ext) else ext))
            side = next((d for d, (dx, dz) in STEP.items() if chars.get((x + dx, z + dz), ' ') == ' '), None)
            for dy in range(1, h):
                if ch == 'D' and dy <= 2:
                    n, pr = self.blocks[(x, y + dy, z)]
                    self.blocks[(x, y + dy, z)] = (front, pr)
                    continue
                if ch == 'O' and dy <= 3:
                    continue
                pane = ch == '%' and dy in (2, 3) or ch == '!' and dy <= 3 or ch == '-' and dy == 3
                if pane:
                    self.set(x, y + dy, z, 'white_stained_glass_pane' if ch == '-' else glass)
                    if side:
                        self.windows.append((x, y + dy, z, side, ch))
                else:
                    self.set(x, y + dy, z, ext(x, dy, z) if callable(ext) else ext)
        self.outer.append((y, h, walls, chars))
        return made

    def lid(self, chars, y, block):
        for (x, z), ch in chars.items():
            if ch != ' ':
                self.set(x, y, z, block)

    def gable(self, boxes, y0, stairs, slab, under, wall):
        best = {}
        for x0, z0, x1, z1, axis in boxes:
            for x in range(x0 - 1, x1 + 2):
                for z in range(z0 - 1, z1 + 2):
                    a, lo, hi = (z, z0 - 1, z1 + 1) if axis == 'x' else (x, x0 - 1, x1 + 1)
                    d = min(a - lo, hi - a)
                    face = ('south' if a - lo < hi - a else 'north') if axis == 'x' else ('east' if a - lo < hi - a else 'west')
                    if a - lo == hi - a:
                        face = None
                    if (x, z) not in best or best[(x, z)][0] < y0 + d:
                        best[(x, z)] = (y0 + d, face)
        for (x, z), (y, face) in best.items():
            if face:
                self.stairs(x, y, z, face, block=stairs)
            else:
                self.slab(x, y, z, slab)
            if y > y0:
                self.set(x, y - 1, z, under)
        for x0, z0, x1, z1, axis in boxes:
            ends = [(x, z) for x in (x0, x1) for z in range(z0, z1 + 1)] if axis == 'x' else [(x, z) for z in (z0, z1) for x in range(x0, x1 + 1)]
            for x, z in ends:
                for y in range(y0 + 1, best[(x, z)][0]):
                    self.set(x, y, z, wall)
        return best

    def lines(self, room, n, solid=True):
        slots = {(x, z): f for x, z, f in self.ring(room, solid_back=solid)}
        found = []
        full_slots = self.ring(room, solid_back=solid)
        have = set(full_slots)
        for x, z, f in full_slots:
            for d in HORIZ:
                if d in (f, OPP[f]):
                    continue
                dx, dz = STEP[d]
                cells = [(x + dx * k, z + dz * k) for k in range(n)]
                if all((cx, cz, f) in have for cx, cz in cells):
                    found.append((cells, f, d))
        self.R.shuffle(found)
        return found

    def run(self, room, names, solid=True):
        for cells, f, d in self.lines(room, len(names), solid):
            dx, dz = STEP[f]
            if any((x + dx, z + dz) not in room.cells or self.taken(room, x + dx, z + dz) for x, z in cells):
                continue
            if any(n in TALLS and (self.get(x, room.y + 2, z) is not None or not full(self.get(x - dx, room.y + 2, z - dz))) for n, (x, z) in zip(names, cells)):
                continue
            if not self.fits(room, cells):
                continue
            for n, (x, z) in zip(names, cells):
                if n:
                    self.put_item(room, n, x, z, f)
            return cells, f, d
        return None

    def put_item(self, room, name, x, z, f, dy=1):
        if name == 'chest':
            self.chests += 1
        if name == 'bookcase':
            self.set(x, room.y + dy, z, 'chiseled_bookshelf', facing=f, **{'slot_%d_occupied' % i: 'false' for i in range(6)})
            self.set(x, room.y + dy + 1, z, 'chiseled_bookshelf', facing=f, **{'slot_%d_occupied' % i: 'false' for i in range(6)})
            self.keep |= {(x, room.y + dy, z), (x, room.y + dy + 1, z)}
            return
        if name in ('lcd_tv',):
            self.item(room, name, x, z, f, dy=dy, lit='false')
            return
        if name == 'generator':
            self.item(room, name, x, z, f, dy=dy, lit='false')
            return
        self.item(room, name, x, z, f, dy=dy)

    def some(self, room, names, count, solid=True):
        names = list(names)
        self.R.shuffle(names)
        done = 0
        for n in names:
            if done >= count:
                break
            if self.run(room, [n], solid):
                done += 1

    def rug(self, room, cells, color):
        for x, z in cells:
            if (x, z) in room.cells and not self.taken(room, x, z) and full(self.get(x, room.y, z)):
                self.set(x, room.y + 1, z, color)

    def living(self, room):
        rugs = self.R.choice(['gray_carpet', 'red_carpet', 'brown_carpet', 'green_carpet', 'blue_carpet'])
        done = None
        options = self.lines(room, 3, False)
        for want in (True, False):
            for cells, f, d in options:
                dx, dz = STEP[f]
                mx, mz = cells[1]
                tv = None
                for k in (5, 4, 6, 3):
                    c = (mx + dx * k, mz + dz * k)
                    back = (c[0] + dx, c[1] + dz)
                    if c in room.cells and (full(self.get(back[0], room.y + 1, back[1])) or not want):
                        tv = c
                        break
                if not tv:
                    continue
                table = (mx + dx * 2, mz + dz * 2)
                if any(not self.fits(room, [c]) for c in cells + [tv, table]) or not self.fits(room, cells + [tv, table]):
                    continue
                for x, z in cells:
                    self.item(room, 'sofa', x, z, f)
                self.item(room, 'wooden_table', *tv)
                self.put_item(room, self.R.choice(['lcd_tv', 'broken_lcd_tv']), tv[0], tv[1], OPP[f], dy=2)
                self.item(room, 'wooden_table', *table)
                side = STEP[d]
                for k, s in ((3, 1), (-1, -1)):
                    a = (cells[0][0] + side[0] * k + dx * 2, cells[0][1] + side[1] * k + dz * 2)
                    if self.chance(0.6) and self.fits(room, [a]):
                        self.item(room, 'armchair', a[0], a[1], OPP[d] if s > 0 else d)
                done = [(c[0] + dx * k, c[1] + dz * k) for c in cells for k in (1, 2, 3)]
                break
            if done:
                break
        self.some(room, ['bookcase', 'bookcase', 'potted_fern', 'potted_dead_bush', 'chest', 'wardrobe', 'armchair', 'trash_bin'], 4)
        if done:
            self.rug(room, done, rugs)

    def kitchen(self, room, dine=True):
        for names in (['fridge', 'kitchen_counter', 'kitchen_sink', 'kitchen_counter', 'stove', 'kitchen_counter'], ['fridge', 'kitchen_counter', 'kitchen_sink', 'stove', 'kitchen_counter'],
                      ['fridge', 'kitchen_sink', 'stove']):
            if self.chance(0.5):
                names = names[::-1]
            if self.run(room, names, False):
                break
        self.run(room, ['kitchen_counter', 'kitchen_counter', 'kitchen_counter'], False) if len(room.cells) > 30 else None
        if dine:
            x0, z0, x1, z1 = self.bounds(room)
            spots = [(x, z, o) for x, z in room.cells for o in (0, 1)]
            spots.sort(key=lambda s: abs(s[0] - (x0 + x1) / 2) + abs(s[1] - (z0 + z1) / 2) + self.R.random())
            for x, z, o in spots:
                ax, az = (1, 0) if o else (0, 1)
                bx, bz = (0, 1) if o else (1, 0)
                t = [(x, z), (x + ax, z + az)]
                chairs = [((cx + bx * s, cz + bz * s), s) for cx, cz in t for s in (-1, 1)]
                if self.fits(room, t + [c for c, _ in chairs]):
                    for c in t:
                        self.item(room, 'wooden_table', *c)
                    for (cx, cz), s in chairs:
                        f = ('south' if s < 0 else 'north') if o else ('east' if s < 0 else 'west')
                        if self.chance(0.8):
                            self.item(room, 'wooden_chair', cx, cz, f)
                    break
        self.some(room, ['trash_bin', 'potted_dead_bush', 'chest'], 2)

    def bath(self, room):
        tub = None
        for cells, f, d in self.lines(room, 2, False):
            if self.fits(room, cells):
                (x, z), (bx, bz) = cells
                self.item(room, 'bathtub', x, z, d)
                self.no_furniture.add((bx, bz))
                self.keep.add((bx, room.y + 1, bz))
                break
        self.run(room, ['toilet']) or self.run(room, ['toilet'], False)
        self.run(room, ['kitchen_sink']) or self.run(room, ['kitchen_sink'], False)

    def bed(self, room, double=True):
        colors = ['red_bed', 'blue_bed', 'white_bed', 'green_bed', 'yellow_bed']
        color = self.R.choice(colors)
        for n in ((2, 1) if double else (1,)):
            hit = False
            for cells, f, d in self.lines(room, n, False):
                dx, dz = STEP[f]
                feet = [(x + dx, z + dz) for x, z in cells]
                if not self.fits(room, cells + feet):
                    continue
                for (x, z), (fx, fz) in zip(cells, feet):
                    self.set(x, room.y + 1, z, color, facing=OPP[f], part='head', occupied='false')
                    self.set(fx, room.y + 1, fz, color, facing=OPP[f], part='foot', occupied='false')
                    self.keep |= {(x, room.y + 1, z), (fx, room.y + 1, fz)}
                side = STEP[d]
                for c in ((cells[-1][0] + side[0], cells[-1][1] + side[1]), (cells[0][0] - side[0], cells[0][1] - side[1])):
                    if self.fits(room, [c]):
                        self.item(room, 'wooden_table', *c)
                        if self.chance(0.6):
                            self.set(c[0], room.y + 2, c[1], self.R.choice(['potted_fern', 'potted_dead_bush']))
                hit = True
                break
            if hit:
                return True
        return False

    def bedroom(self, room):
        self.bed(room)
        self.run(room, ['wardrobe', 'wardrobe']) or self.run(room, ['wardrobe'])
        self.some(room, ['armchair', 'potted_dead_bush', 'chest', 'suitcase', 'bookcase'], 3)

    def kids(self, room):
        self.bed(room, double=False)
        if len(room.cells) > 26 and self.chance(0.5):
            self.bed(room, double=False)
        for x, z, f in self.R.sample(self.ring(room), len(self.ring(room))):
            dx, dz = STEP[f]
            if self.fits(room, [(x, z), (x + dx, z + dz)]):
                self.item(room, 'school_desk', x, z, f)
                self.item(room, 'wooden_chair', x + dx, z + dz, OPP[f])
                break
        self.run(room, ['wardrobe'])
        self.some(room, ['toy_box', 'plush_bear', 'plush_rabbit', 'bookcase', 'backpack'], 4, False)
        x0, z0, x1, z1 = self.bounds(room)
        cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
        self.rug(room, [(cx + i, cz + j) for i in (-1, 0, 1) for j in (-1, 0, 1)], self.R.choice(['light_blue_carpet', 'pink_carpet', 'lime_carpet', 'orange_carpet']))

    def study(self, room):
        for x, z, f in self.ring(room):
            dx, dz = STEP[f]
            if self.fits(room, [(x, z), (x + dx, z + dz)]):
                self.item(room, 'wooden_table', x, z)
                self.item(room, 'computer_monitor', x, z, f, dy=2, lit='false')
                self.item(room, 'office_chair', x + dx, z + dz, OPP[f])
                break
        self.run(room, ['bookcase', 'bookcase']) or self.run(room, ['bookcase'])
        self.some(room, ['filing_cabinet', 'potted_fern', 'armchair', 'chest'], 3)

    def store(self, room):
        self.run(room, ['store_shelf', 'store_shelf']) or self.run(room, ['store_shelf'])
        self.some(room, ['locker', 'chest', 'water_jugs', 'trash_bin', 'duffel_bag', 'watering_cans'], 4)

    def garage(self, room):
        self.run(room, ['store_shelf', 'locker']) or self.run(room, ['locker'])
        self.some(room, ['jerry_can', 'oil_drum', 'wheelbarrow', 'trash_bin', 'chest'], 3)

    def hall(self, room):
        self.some(room, self.R.sample(['potted_fern', 'wardrobe', 'suitcase', 'duffel_bag', 'trash_bin', 'stool'], 3), 2)

    def furnish(self, mood):
        kinds = {'L': self.living, 'K': self.kitchen, 'H': self.bath, 'B': self.bedroom, 'Q': self.kids, 'N': self.study, 's': self.store, 'G': self.garage, 'C': self.hall}
        for room in sorted(self.rooms, key=lambda r: (r.y, -len(r.cells))):
            if room.kind in kinds:
                kinds[room.kind](room)
            self.lights(room, step=4)
            self.mood(room, mood)
        order = sorted(self.rooms, key=lambda r: 'BsLKNQC'.find(r.kind) if r.kind in 'BsLKNQC' else 99)
        for room in order:
            if self.chests < 2 and not self.run(room, ['chest']):
                self.run(room, ['chest'], False)

    def mood(self, room, mood):
        pools = {'evac': ['scattered_papers', 'dead_leaves', 'scattered_papers'], 'siege': ['blood_pool', 'shell_casings', 'broken_glass', 'debris'],
                 'looted': ['debris', 'scattered_papers', 'broken_glass', 'dead_leaves'], 'wild': ['dead_leaves', 'dead_leaves', 'debris'], 'quiet': ['scattered_papers', 'dead_leaves']}
        n = {'evac': 12, 'siege': 11, 'looted': 8, 'wild': 10, 'quiet': 20}[mood]
        cells = sorted(room.cells)
        for _ in range(max(1, len(cells) // n)):
            x, z = self.R.choice(cells)
            if not self.taken(room, x, z) and full(self.get(x, room.y, z)) and (x, z) not in self.spare:
                self.mod(self.R.choice(pools[mood]), x, room.y + 1, z, self.R.choice(HORIZ))
        if mood == 'evac' and room.kind in 'BCL':
            self.some(room, ['suitcase', 'duffel_bag'], 1, False)
        rate = {'siege': 0.35, 'looted': 0.12, 'evac': 0.05, 'wild': 0.1, 'quiet': 0.12}[mood]
        if room.kind in 'LKBCG' and sum(self.bodies.values()) < 2 and self.chance(rate):
            pool = [b for b in ('corpse_bitten', 'corpse_skeleton', 'corpse_torso', 'corpse_legless') if b not in self.bodies]
            x, z = self.R.choice(cells)
            if pool and self.fits(room, [(x, z), (x, z - 1)]):
                name = self.R.choice(pool)
                self.item(room, name, x, z, 'north')
                self.no_furniture.add((x, z - 1))
                self.bodies[name] = 1

    def collapse(self, cx, cy, cz, rx, ry, rz, floor=0):
        gone = set()
        for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
            for y in range(max(floor + 1, int(cy - ry) - 1), int(cy + ry) + 2):
                for z in range(int(cz - rz) - 1, int(cz + rz) + 2):
                    d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2
                    if d < 1 - self.R.random() * 0.3 and (x, z) not in self.spare and self.get(x, y, z) is not None:
                        self.set(x, y, z, None)
                        self.keep.discard((x, y, z))
                        gone.add((x, z))
        doors = {c for r in self.rooms for c in r.clear}
        for x, z in sorted(gone):
            if (x, z) in doors or (x, z) in self.no_furniture or not self.chance(0.4):
                continue
            for y in range(int(cy + ry), 0, -1):
                if self.get(x, y, z) is None and full(self.get(x, y - 1, z)):
                    if y <= cy:
                        if self.chance(0.75):
                            self.slab(x, y, z, self.R.choice(DEBRIS_SLABS))
                        else:
                            self.mod('debris', x, y, z, self.R.choice(HORIZ))
                    break

    def shatter(self, rate):
        for x, y, z, side, ch in self.windows:
            if self.chance(rate):
                self.set(x, y, z, None)
                if y - 1 > 0 and self.chance(0.25):
                    dx, dz = STEP[OPP[side]]
                    if self.get(x + dx, y - 2, z + dz) is None and full(self.get(x + dx, y - 3, z + dz)):
                        self.mod('broken_glass', x + dx, y - 2, z + dz, self.R.choice(HORIZ))

    def board(self, rate, top=4):
        groups = collections.defaultdict(list)
        for x, y, z, side, ch in self.windows:
            if y <= top and self.get(x, y, z) in GLASS:
                groups[(side, z if side in ('north', 'south') else x, (x if side in ('north', 'south') else z) // 4)].append((x, y, z, side))
        for cells in groups.values():
            if self.chance(rate):
                self.boards += cells

    def wear(self, swaps, rate):
        for (x, y, z), (name, props) in list(self.blocks.items()):
            if name in swaps and self.chance(rate):
                self.blocks[(x, y, z)] = (self.R.choice(swaps[name]), {})

    def ivy(self, rate, longest=7, test=None):
        for (x, y, z), (name, _) in list(self.blocks.items()):
            if y < 2 or not full(name) or 'leaves' in name or (x, z) not in self.mask or not self.chance(rate) or test and not test(x, y, z):
                continue
            for d, (dx, dz) in STEP.items():
                vx, vz = x + dx, z + dz
                if (vx, vz) in self.mask or not self.inside(vx, vz) or self.get(vx, y, vz) is not None:
                    continue
                for i in range(self.R.randint(2, longest)):
                    yy = y - i
                    if yy < 1 or self.get(vx, yy, vz) is not None or not full(self.get(x, yy, z)):
                        break
                    self.set(vx, yy, vz, 'vine', **{f: 'true' if f == OPP[d] else 'false' for f in ('north', 'south', 'east', 'west', 'up')})
                break

    def webs(self, rate):
        for room in self.rooms:
            y = room.y + room.h - 1
            for x, z, f in self.ring(room):
                if self.get(x, y, z) is None and full(self.get(x, y + 1, z)) and self.chance(rate):
                    self.set(x, y, z, 'cobweb')

    def lawn(self, wild=0.3):
        near = {}
        for x in range(SX):
            for z in range(SZ):
                near[(x, z)] = min(max(abs(x - a), abs(z - b)) for a, b in self.mask)
                if (x, z) in self.mask and self.get(x, 0, z) is not None:
                    continue
                v = self.n(x, z, 5, 3)
                block = 'coarse_dirt' if v > 0.78 else 'moss_block' if v < 0.14 else 'grass_block'
                if self.get(x, 0, z) is None:
                    self.set(x, 0, z, block, **({'snowy': 'false'} if block == 'grass_block' else {}))
        self.near = near

    def undergrowth(self, wild=0.35, bushes=0.1):
        for (x, z), d in sorted(self.near.items()):
            if (x, z) in self.mask or self.get(x, 1, z) is not None or not full(self.get(x, 0, z)):
                continue
            soil = self.get(x, 0, z) in ('grass_block', 'moss_block', 'coarse_dirt', 'podzol', 'rooted_dirt')
            r = self.R.random()
            if not soil:
                if r < 0.05:
                    self.mod('dead_leaves', x, 1, z, self.R.choice(HORIZ))
                elif r < 0.08:
                    self.set(x, 1, z, 'moss_carpet')
                continue
            if d <= 4:
                v = self.n(x, z, 4, 9)
                if v > 0.72 and d >= 2 and r < 0.5 + bushes:
                    self.set(x, 1, z, 'oak_leaves', persistent='true', distance='1', waterlogged='false')
                elif v < 0.4:
                    self.set(x, 1, z, 'moss_carpet')
                elif r < 0.3:
                    self.mod('dead_leaves', x, 1, z, self.R.choice(HORIZ))
                elif r < 0.7:
                    self.set(x, 0, z, self.R.choice(['packed_mud', 'gravel', 'packed_mud']) if v > 0.6 else 'packed_mud')
                else:
                    self.set(x, 1, z, 'moss_carpet')
            elif r < wild:
                self.set(x, 1, z, self.R.choice(['short_grass', 'short_grass', 'short_grass', 'fern', 'fern', 'short_grass', 'short_grass', 'short_grass', 'fern', 'short_grass', 'short_grass', 'dandelion'] if self.get(x, 0, z) != 'coarse_dirt' else ['dead_bush', 'short_grass']))

    def bush(self, x, z):
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                for dy in (1, 2):
                    if self.inside(x + dx, z + dz) and self.get(x + dx, dy, z + dz) is None and (x + dx, z + dz) not in self.mask and abs(dx) + abs(dz) < 3 - dy and (dy == 1 or not (dx or dz)):
                        self.set(x + dx, dy, z + dz, 'oak_leaves', persistent='true', distance='1', waterlogged='false')

    def fence(self, block, gaps, rate=0.75, sides='nsew', inset=1):
        a, b = inset, SX - 1 - inset
        cells = []
        for i in range(a, b + 1):
            if 'n' in sides:
                cells.append((i, a))
            if 's' in sides:
                cells.append((i, b))
            if 'w' in sides:
                cells.append((a, i))
            if 'e' in sides:
                cells.append((b, i))
        for x, z in set(cells):
            if any(x0 <= x <= x1 and z0 <= z <= z1 for x0, z0, x1, z1 in gaps):
                continue
            if self.n(x, z, 5, 21) < rate and self.get(x, 1, z) is None:
                self.set(x, 1, z, block)

    def strip(self, x0, z0, x1, z1, blocks, rate=1.0):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if (x, z) not in self.mask and self.chance(rate):
                    self.set(x, 0, z, self.R.choice(blocks))

    def prop(self, name, x, z, facing='north', y=1, **props):
        if self.get(x, y, z) is None and full(self.get(x, y - 1, z)):
            self.mod(name, x, y, z, facing, **props)
            self.keep.add((x, y, z))
            return True
        return False

    def deliver(self):
        self.validate(verbose=False)
        for x, y, z, side in self.boards:
            dx, dz = STEP[side]
            if self.get(x, y, z) in GLASS and self.get(x + dx, y, z + dz) in (None, 'air', 'vine', 'moss_carpet', 'short_grass'):
                self.mod('wooden_barricade', x + dx, y, z + dz, side)
        self.finish(verbose=False)
        report = self.check()
        values = collections.Counter(n for n, _ in self.blocks.values() if n in ('iron_block', 'coal_block', 'bookshelf', 'gold_block', 'anvil', 'hopper'))
        report['value'] = dict(values)
        report['chests'] = sum(1 for n, _ in self.blocks.values() if n == 'chest')
        report['count'] = collections.Counter(n[13:] for n, _ in self.blocks.values() if n.startswith('deadmeridian:'))
        self.nbt = {k: v for k, v in self.nbt.items() if self.get(*k) in ('chest', 'barrel')}
        for x in range(SX):
            for z in range(SZ):
                for y in range(1, SY):
                    if self.get(x, y, z) is None:
                        self.set(x, y, z, 'air')
        Struct.save(self, os.path.join(BUILDINGS_DATA, 'structure', self.path + '.nbt'))
        return report


def hearth(p, x, z, y1, block='bricks'):
    for y in range(1, y1 + 1):
        for dx in (0, 1):
            p.set(x + dx, y, z, block)
            p.set(x + dx, y, z - 1, block)
    p.mask |= {(x, z), (x + 1, z), (x, z - 1), (x + 1, z - 1)}


BRICK_G = ["##%%%#%%##%%%###-###", "#KKKKKKK#CCCCC#HHHH#", "%KKKKKKK#CCCCCDHHHH-", "%KKKKKKKOCCCCC#HHHH#", "#KKKKKKKOCCCCC#HHHH#", "#KKKKKKK#CCCCC#############",
           "###OOO###CCCCC#ssss#GGGGGG#", "#LLLLLLL#CCCCC#ssss#GGGGGG#", "%LLLLLLL#CCCCC#ssss#GGGGGG%", "%LLLLLLLOCCCCC#ssssDGGGGGG%", "%LLLLLLLOCCCCC#ssss#GGGGGG#",
           "#LLLLLLL#CCCCCDssss#GGGGGG#", "#LLLLLLL#CCCCC#ssss#GGGGGG#", "##%%%%%###D%####%%###OOOO##"]
BRICK_U = ["##%%%#%%##%%%###%%##", "#QQQQQQQ#CCCCC#HHHH#", "%QQQQQQQ#CCCCCDHHHH-", "%QQQQQQQDCCCCC#HHHH#", "#QQQQQQQ#CC=__#HHHH#", "#QQQQQQQ#CC=__######", "#########CC=__#NNNN#",
           "#BBBBBBB#CC=__#NNNN#", "%BBBBBBB#CC=__#NNNN%", "%BBBBBBBDCC===#NNNN%", "%BBBBBBB#CCCCC#NNNN#", "#BBBBBBB#CCCCCDNNNN#", "#BBBBBBB#CCCCC#NNNN#", "##%%%%%###%%%###%%##"]


def brick_house(name, seed, mood, vehicle, hurt):
    p = Home(name, seed)
    x0, z0 = 3, 7

    def ext(x, dy, z):
        return 'stone_bricks' if dy == 0 else 'bricks'
    p.plan(0, 5, x0, z0, BRICK_G, ext, floor='spruce_planks', floors={'K': 'polished_andesite', 'H': 'polished_diorite', 'G': 'smooth_stone', 's': 'smooth_stone', 'O': 'spruce_planks'})
    chars = p.outer[-1][3]
    p.lid(chars, 5, 'oak_planks')
    for r in range(5, 14):
        for c in range(20, 27):
            p.set(x0 + c, 5, z0 + r, 'bricks' if c == 26 or r in (5, 13) else 'smooth_stone')
            if c == 26 or r in (5, 13):
                p.slab(x0 + c, 6, z0 + r, 'stone_brick_slab')
    p.plan(5, 5, x0, z0, BRICK_U, lambda x, dy, z: 'stone_bricks' if dy == 0 else 'bricks', floor='oak_planks', floors={'H': 'polished_diorite'})
    for x in range(x0, x0 + 20):
        for z in range(z0, z0 + 14):
            p.set(x, 10, z, 'oak_planks')
    p.flight(x0 + 12, z0 + 8, 0, 5, 'north')
    p.gable([(x0, z0, x0 + 19, z0 + 13, 'x')], 10, 'deepslate_tile_stairs', 'deepslate_tile_slab', 'deepslate_tiles', 'bricks')
    hearth(p, x0 + 4, z0 - 1, 18)
    for x in range(x0 + 8, x0 + 14):
        for z in range(z0 + 14, z0 + 17):
            p.set(x, 0, z, 'stone_bricks')
            p.slab(x, 4, z, 'dark_oak_slab', 'top')
    for x in (x0 + 8, x0 + 13):
        for y in range(1, 4):
            p.set(x, y, z0 + 16, 'dark_oak_fence')
    p.strip(x0 + 10, z0 + 17, x0 + 11, 33, ['stone_bricks', 'gravel', 'mossy_stone_bricks'], 0.85)
    p.strip(x0 + 21, z0 + 14, x0 + 24, 33, ['gravel', 'gravel', 'light_gray_concrete', 'coarse_dirt'])
    p.lawn()
    p.furnish(mood)
    p.prop('wooden_bench', x0 + 12, z0 + 14, 'south')
    if vehicle == 'garage':
        car(p, 'sedan_blue', x0 + 22, z0 + 8, 'north')
    elif vehicle:
        car(p, vehicle, x0 + 22, z0 + 18, 'north')
    if hurt == 'corner':
        p.collapse(x0 + 19, 11.5, z0 + 0.5, 6, 6, 5, floor=5)
    elif hurt == 'roof':
        p.collapse(x0 + 6, 14, z0 + 9, 4.5, 4, 4, floor=5)
    p.shatter(0.35 if hurt else 0.15)
    p.wear({'bricks': ['mossy_cobblestone', 'cobblestone', 'granite']}, 0.02)
    p.fence('dark_oak_fence', [(x0 + 9, 30, x0 + 12, 33), (x0 + 20, 30, x0 + 25, 33)], 0.7)
    p.prop('mailbox', x0 + 13, 31, 'south')
    for x, z in ((5, 27), (26, 3), (30, 4)):
        p.tree(x, z, p.R.randint(4, 6), leaves=p.R.choice(['oak_leaves', 'birch_leaves']))
    for x, z in ((x0 + 3, z0 + 15), (x0 + 6, z0 + 16), (x0 + 16, z0 + 15), (4, 3), (12, 2)):
        p.bush(x, z)
    p.prop('trash_bin', x0 + 20, z0 + 15, 'south')
    p.prop('wheelbarrow', 22, 4, 'east')
    if mood == 'siege':
        p.board(0.5)
    p.ivy(0.035)
    p.webs(0.04)
    p.undergrowth()
    p.entry = (x0 + 10, 1, z0 + 14)
    return p


WOOD_G = ["##%%%%#####%%%%%%###-###", "#KKKKKKKK#LLLLLLLL#HHHH#", "%KKKKKKKK#LLLLLLLL#HHHH#", "%KKKKKKKKOLLLLLLLLDHHHH#", "%KKKKKKKKOLLLLLLLL#HHHH#", "#KKKKKKKKOLLLLLLLL######",
          "#KKKKKKKK#LLLLLLLLDssss%", "#KKKKKKKK#LLLLLLLL#ssss#", "########O##%%D%%%%##D###", "#QQQQQQ#CC#", "%QQQQQQDCC#", "%QQQQQQ#CC%", "#QQQQQQ#CC%", "########CC#", "#BBBBBB#CC#", "%BBBBBBDCC#",
          "%BBBBBB#CCD", "#BBBBBB#CC#", "##%%%###%%#"]


def wooden_house(name, seed, mood, vehicle, hurt):
    p = Home(name, seed)
    x0, z0 = 4, 4
    corners = {(x0, z0), (x0 + 23, z0), (x0 + 23, z0 + 8), (x0, z0 + 18), (x0 + 10, z0 + 18), (x0 + 10, z0 + 8)}

    def ext(x, dy, z):
        return 'cobblestone' if dy == 0 else 'dark_oak_wood' if (x, z) in corners else 'cobblestone' if dy == 1 else 'spruce_planks'
    p.plan(0, 5, x0, z0, WOOD_G, ext, inner='stripped_oak_wood', floor='oak_planks', floors={'K': 'terracotta', 'H': 'white_terracotta', 's': 'cobblestone', 'B': 'birch_planks', 'Q': 'birch_planks'},
           front='spruce_door', door='spruce_door')
    chars = p.outer[-1][3]
    p.lid(chars, 5, 'spruce_planks')
    p.gable([(x0, z0, x0 + 23, z0 + 8, 'x'), (x0, z0, x0 + 10, z0 + 18, 'z')], 5, 'dark_oak_stairs', 'dark_oak_slab', 'dark_oak_planks', 'spruce_planks')
    for x in range(x0 + 11, x0 + 24):
        for z in range(z0 + 9, z0 + 14):
            p.set(x, 0, z, 'spruce_planks')
            if z > z0 + 9:
                p.slab(x, 4, z, 'dark_oak_slab', 'top')
            elif p.get(x, 5, z) is None:
                p.slab(x, 4, z, 'dark_oak_slab', 'top')
    for x in range(x0 + 11, x0 + 24):
        p.slab(x, 4, z0 + 9, 'dark_oak_slab', 'top')
    for x in range(x0 + 12, x0 + 24):
        post = x in (x0 + 12, x0 + 16, x0 + 19, x0 + 23)
        if post:
            for y in (1, 2, 3):
                p.set(x, y, z0 + 13, 'spruce_fence')
        elif x < x0 + 16 or x > x0 + 19:
            p.set(x, 1, z0 + 13, 'spruce_fence')
    for z in range(z0 + 10, z0 + 13):
        p.set(x0 + 23, 1, z, 'spruce_fence')
    hearth(p, x0 + 13, z0 - 1, 11, 'cobblestone')
    tree = hurt == 'tree'
    tx, tz = x0 + 14, z0 + 4
    if tree:
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                p.set(tx + dx, 0, tz + dz, 'rooted_dirt')
                p.no_furniture.add((tx + dx, tz + dz))
        p.set(tx, 1, tz, 'oak_log', axis='y')
        p.keep.add((tx, 1, tz))
    p.strip(x0 + 17, z0 + 14, x0 + 18, 33, ['packed_mud', 'gravel'], 0.8)
    p.lawn()
    p.furnish(mood)
    if tree:
        for (x, y, z) in [k for k in p.blocks if k[1] >= 5 and abs(k[0] - tx) + abs(k[2] - tz) <= 4 and max(abs(k[0] - tx), abs(k[2] - tz)) <= 3]:
            if p.chance(0.93):
                p.set(x, y, z, None)
        p.tree(tx, tz, 13)
        p.set(tx, 0, tz, 'rooted_dirt')
        for dx, dz, dy in ((1, 0, 10), (2, 0, 10), (-1, 0, 11), (0, 1, 11), (0, -1, 10), (0, -2, 10)):
            p.set(tx + dx, dy, tz + dz, 'oak_log', axis='x' if dx else 'z')
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                for dy in range(10, 16):
                    if dx * dx + dz * dz + ((dy - 12) * 1.5) ** 2 < 15 and p.get(tx + dx, dy, tz + dz) is None and p.chance(0.8):
                        p.set(tx + dx, dy, tz + dz, 'oak_leaves', persistent='true', distance='1', waterlogged='false')
    elif hurt == 'roof':
        p.collapse(x0 + 5, 9, z0 + 14, 4.5, 4, 4)
    p.shatter(0.3)
    for x, f in ((x0 + 21, 'west'), (x0 + 20, 'south')):
        p.prop('wooden_chair', x, z0 + 11, f)
    p.prop('wooden_bench', x0 + 15, z0 + 9, 'south')
    for x in range(19, 27):
        for z in range(24, 30):
            if (x - 19) % 3 == 0:
                p.set(x, 0, z, 'coarse_dirt')
            elif x < 26 and z < 29:
                p.set(x, 0, z, 'podzol', snowy='false')
                if p.chance(0.75):
                    p.prop('grow_bed', x, z, 'north')
    p.prop('watering_cans', 18, 26, 'east')
    p.prop('wheelbarrow', 27, 25, 'north')
    for x in (4, 8):
        for y in (1, 2, 3):
            p.set(x, y, 27, 'oak_fence')
    for x in range(4, 9):
        p.set(x, 3, 27, 'oak_fence')
    p.keep |= {(5, 2, 27), (7, 2, 27)}
    p.mod('swing_seat', 5, 2, 27, 'south')
    p.mod('swing_seat', 7, 2, 27, 'south')
    if vehicle:
        car(p, vehicle, 29, 18, 'north')
        p.strip(28, 15, 31, 33, ['packed_mud', 'gravel', 'coarse_dirt'], 0.6)
    p.fence('spruce_fence', [(20, 30, 23, 33), (28, 30, 31, 33)], 0.6)
    p.prop('mailbox', 24, 31, 'south')
    for x, z in ((30, 3), (3, 31), (14, 30)):
        p.tree(x, z, p.R.randint(5, 7), leaves='oak_leaves')
    for x, z in ((2, 10), (2, 15), (12, 24), (30, 10), (17, 20), (25, 19)):
        p.bush(x, z)
    if mood == 'siege':
        p.board(0.5)
    p.ivy(0.07)
    p.webs(0.05)
    p.undergrowth(0.5, 0.2)
    p.entry = (x0 + 17, 1, z0 + 14)
    return p


PLASTER_G = ["##%%%%###-###%%%%%##", "#ssss#HHHH#KKKKKKKK#", "#ssss#HHHH#KKKKKKKK%", "#ssss#HHHH#KKKKKKKK%", "##D####D###KKKKKKKK%", "#CCCCCCCCCLLLLLLLLL#", "#CCCCCCCCCLLLLLLLLL!", "#CCCCCCCCCLLLLLLLLL!",
             "#CCCCCCCCCLLLLLLLLL!", "#CCCCCCCCCLLLLLLLLL!", "#######CCCLLLLLLLLL!", "#NNNNNDCCCLLLLLLLLL!", "%NNNNN#CCCLLLLLLLLL#", "##%%%###D##!!!!!!!##"]
PLASTER_U = ["##%%%%%###-####%%%%%##", "#QQQQQQQ#HHHH#BBBBBBB#", "%QQQQQQQ#HHHH#BBBBBBB!", "%QQQQQQQ#HHHH#BBBBBBB!", "#D#######D####BBBBBBB!", "#C_____=CCCCCDBBBBBBB!", "#C_____=CCCCC#BBBBBBB!",
             "#C======CCCCC#BBBBBBB#", "%CCCCCCCCCCCC#BBBBBBB#", "#CCCCCCCCCCCC#BBBBBBB#", "##%%%%##%%%%####!!!!##"]


def plaster_house(name, seed, mood, vehicle, hurt):
    p = Home(name, seed)
    x0, z0 = 3, 8
    ux, uz = x0 + 2, z0 + 3

    def ext(x, dy, z):
        return 'gray_concrete' if dy == 0 else 'stripped_dark_oak_log' if z == z0 + 13 and x0 + 5 <= x <= x0 + 10 else 'white_concrete'
    p.plan(0, 5, x0, z0, PLASTER_G, ext, floor='polished_andesite', inner='white_concrete', floors={'K': 'smooth_stone', 'L': 'birch_planks', 'N': 'birch_planks', 'H': 'light_gray_concrete'},
           front='dark_oak_door', door='birch_door', glass='glass_pane')
    for (x, y, z), (n, pr) in list(p.blocks.items()):
        if n == 'stripped_dark_oak_log':
            p.blocks[(x, y, z)] = (n, {'axis': 'y'})
    p.lid(p.outer[-1][3], 5, 'smooth_stone')
    for x, z in p.outer[-1][2]:
        p.set(x, 5, z, 'gray_concrete')
    p.plan(5, 5, ux, uz, PLASTER_U, lambda x, dy, z: 'gray_concrete' if dy == 0 else 'light_gray_concrete' if x >= x0 + 16 else 'white_concrete', inner='white_concrete', floor='birch_planks',
           floors={'H': 'light_gray_concrete'}, door='birch_door', rail='dark_oak_fence')
    up = p.outer[-1][3]
    for x in range(ux, ux + 22):
        for z in range(uz, uz + 11):
            edge = x in (ux, ux + 21) or z in (uz, uz + 10)
            p.set(x, 10, z, 'gray_concrete' if edge else 'smooth_stone')
            if edge:
                p.slab(x, 11, z, 'smooth_stone_slab')
    for x in range(x0 + 20, x0 + 24):
        for z in range(uz, uz + 11):
            p.set(x, 0, z, 'smooth_stone')
            p.mask.add((x, z))
    for z in (uz, uz + 10):
        for y in range(1, 5):
            p.set(x0 + 23, y, z, 'polished_andesite')
    p.flight(x0 + 8, z0 + 8, 0, 5, 'west', tread='birch_stairs', deck='birch_planks')
    for x in range(x0, x0 + 20):
        for z in range(z0, z0 + 3):
            if x in (x0, x0 + 19) or z == z0:
                p.set(x, 6, z, 'iron_bars')
    for z in range(z0 + 3, z0 + 14):
        p.set(x0, 6, z, 'iron_bars')
        p.set(x0 + 1, 6, z, 'iron_bars') if z == z0 + 13 else None
    for x in range(x0 + 11, x0 + 19):
        for z in range(z0 + 14, z0 + 18):
            p.set(x, 0, z, 'spruce_planks')
    for x in range(x0 + 7, x0 + 10):
        p.slab(x, 3, z0 + 14, 'smooth_stone_slab', 'top')
    p.strip(x0 + 8, z0 + 14, x0 + 8, 33, ['smooth_stone', 'andesite', 'smooth_stone'])
    p.strip(x0 + 21, z0 + 14, x0 + 23, 33, ['gray_concrete', 'gray_concrete', 'gravel', 'andesite'])
    p.lawn()
    p.furnish(mood)
    p.prop('ac_unit', x0 + 5, z0 + 5, 'south', y=11)
    p.prop('folding_chair', x0 + 12, z0 + 15, 'south')
    p.prop('folding_chair', x0 + 16, z0 + 15, 'south')
    p.prop('wooden_table', x0 + 14, z0 + 15)
    if vehicle:
        car(p, vehicle, x0 + 21, z0 + 6, 'north')
    if hurt == 'corner':
        p.collapse(ux + 3, 9, uz + 1, 5, 4.5, 4, floor=0)
        p.collapse(x0 + 19, 3, z0 + 2, 2.2, 3, 2.5)
    elif hurt == 'wall':
        p.collapse(ux + 20, 9, uz + 9, 4, 4, 4, floor=5)
    p.shatter(0.45 if hurt else 0.2)
    p.wear({'white_concrete': ['light_gray_concrete', 'diorite', 'white_terracotta'], 'smooth_stone': ['stone', 'andesite']}, 0.05)
    for x in range(1, 33):
        for z in (1, 32):
            if z == 32 and (x0 + 6 <= x <= x0 + 10 or x0 + 20 <= x <= x0 + 24):
                continue
            if p.n(x, z, 6, 5) < 0.72 and p.get(x, 1, z) is None:
                p.set(x, 1, z, 'light_gray_concrete' if x % 4 == 1 else 'stone_brick_wall')
    for x in (x0 + 2, x0 + 4):
        p.prop('large_planter', x, z0 + 15, 'south')
    p.prop('mailbox', x0 + 10, 31, 'south')
    for x, z in ((29, 5), (4, 28)):
        p.tree(x, z, p.R.randint(4, 6), leaves='birch_leaves', log='birch_log')
    for x, z in ((5, 4), (10, 4), (16, 4), (30, 14), (30, 20), (16, 29), (20, 28)):
        p.bush(x, z)
    if mood == 'siege':
        p.board(0.4)
    p.ivy(0.02)
    p.webs(0.03)
    p.undergrowth(0.25)
    p.entry = (x0 + 8, 1, z0 + 14)
    return p


FRAME_G = ["######%%%%######", "#HHHH#KKKKKKKKK#", "#HHHH#KKKKKKKKK#", "#HHHH#KKKKKKKKK#", "##D###KKKKKKKKK#"] + ["#LLLLLLLLLLLLLL#"] * 12 + ["####!!!D!!!!####"]
FRAME_U = ["   ###%%%%###   ", "   #BBBBBBBB#   ", "   #BBBBBBBB#   ", "   #BBBBBBBB#   ", "   #BBBBBBBB#   ", "   ##D#######   ", "   #QQQQQQQQ#   ", "   #QQQQQQQQ#   ", "   #QQQQQQQQ#   ", "   #QQ======#   "]


def frame_house(name, seed, mood, vehicle, hurt):
    p = Home(name, seed)
    x0, z0 = 9, 6
    back, front = z0, z0 + 17
    p.plan(0, 5, x0, z0, FRAME_G, lambda x, dy, z: 'cobblestone' if dy == 0 else 'stripped_spruce_wood', inner='birch_planks', floor='spruce_planks',
           floors={'H': 'polished_andesite', 'K': 'polished_andesite'}, front='spruce_door', door='birch_door', glass='glass_pane')
    for x in range(x0 + 3, x0 + 13):
        for z in range(z0, z0 + 10):
            p.set(x, 5, z, 'birch_planks')
    p.plan(5, 5, x0, z0, FRAME_U, 'birch_planks', inner='birch_planks', floor='birch_planks', door='birch_door', rail='birch_fence')
    skin = {}
    for i in range(8):
        for c in (i, 15 - i):
            skin[x0 + c] = (2 * i + 1, 2 * i + 2)
    for (x, y, z) in list(p.blocks):
        if x in skin and z0 <= z <= front and y > skin[x][1]:
            p.set(x, y, z, None)
    for i in range(8):
        for c, f in ((i, 'east'), (15 - i, 'west')):
            x = x0 + c
            for z in range(z0 - 1, front + 2):
                p.set(x, 2 * i + 1, z, 'dark_oak_planks')
                p.stairs(x, 2 * i + 2, z, f, block='dark_oak_stairs')
                if i and z0 <= z <= front:
                    p.set(x, 2 * i, z, 'stripped_spruce_wood', axis='x')
    for z in range(z0 - 1, front + 2):
        p.slab(x0 + 7, 17, z, 'dark_oak_slab')
        p.slab(x0 + 8, 17, z, 'dark_oak_slab')
    for z, is_front in ((back, False), (front, True)):
        for c in range(1, 15):
            x = x0 + c
            lo = 2 * min(c, 15 - c)
            for y in range(1, lo):
                door = is_front and c == 7 and y <= 2
                if door:
                    continue
                if is_front:
                    frame = c in (3, 12, 6, 9) or y in (5, 10) or y == lo - 1
                    if 3 <= c <= 12 and not frame:
                        p.set(x, y, z, 'glass_pane')
                        p.windows.append((x, y, z, 'south', '!'))
                    else:
                        p.set(x, y, z, 'stripped_spruce_wood', axis='y')
                elif p.get(x, y, z) is None or p.get(x, y, z) not in GLASS:
                    win = 6 <= c <= 9 and y in (7, 8)
                    p.set(x, y, z, 'glass_pane') if win else p.set(x, y, z, 'stripped_spruce_wood', axis='y')
    p.windows = [w for w in p.windows if p.get(w[0], w[1], w[2]) in GLASS]
    p.door(x0 + 7, 1, front, 'south', open_=True, block='spruce_door')
    p.flight(x0 + 4, z0 + 14, 0, 5, 'north', tread='spruce_stairs', deck='spruce_planks')
    for x in range(x0 + 2, x0 + 14):
        for z in range(front + 1, front + 5):
            p.set(x, 0, z, 'spruce_planks')
    for x in range(x0 + 2, x0 + 14):
        if not x0 + 6 <= x <= x0 + 9:
            p.set(x, 1, front + 4, 'spruce_fence')
    for x in (x0 - 1, x0 + 16):
        for z in range(z0 - 1, front + 2):
            p.mask.add((x, z))
    p.strip(x0 + 7, front + 5, x0 + 8, 33, ['gravel', 'packed_mud', 'cobblestone'], 0.85)
    p.lawn()
    p.furnish(mood)
    for room in p.rooms:
        if room.kind == 'L':
            p.run(room, ['bookcase', 'bookcase', 'bookcase'], False)
            p.some(room, ['armchair', 'potted_fern', 'duffel_bag', 'stool'], 3, False)
        if room.kind == 'L' and mood == 'siege':
            p.some(room, ['water_jugs', 'food_containers', 'radio_station', 'blanket_pile', 'relief_boxes'], 3, False)
    if vehicle:
        car(p, vehicle, 27, 20, 'north')
        p.strip(26, 18, 29, 33, ['gravel', 'packed_mud', 'coarse_dirt'], 0.8)
    for z in range(10, 16):
        for y in (1, 2):
            if p.chance(0.95 - 0.35 * (y - 1)) and (y == 1 or p.get(6, 1, z)):
                p.set(6, y, z, 'spruce_log', axis='x')
    p.prop('generator', 27, 10, 'west', lit='false')
    p.prop('jerry_can', 27, 11, 'west')
    if hurt == 'roof':
        p.collapse(x0 + 12, 10, z0 + 12, 3.5, 4, 4, floor=1)
    p.shatter(0.25 if hurt else 0.1)
    p.prop('campfire', 5, 26)
    p.set(5, 1, 26, 'campfire', facing='north', lit='false', signal_fire='false', waterlogged='false')
    for x, z, f in ((4, 24, 'south'), (7, 26, 'west')):
        p.prop('folding_chair', x, z, f)
    if mood == 'siege':
        p.boards += [(x, y, z, s) for x, y, z, s, _ in p.windows if y <= 3 and p.chance(0.75)]
        for x in (x0 + 4, x0 + 5, x0 + 10, x0 + 11):
            p.prop('sandbag', x, front + 5, 'south')
    for x, z in ((4, 5), (29, 4), (30, 28), (3, 18)):
        p.tree(x, z, p.R.randint(6, 8), leaves='spruce_leaves', log='spruce_log')
    for x, z in ((4, 11), (29, 14), (12, 30), (22, 30)):
        p.bush(x, z)
    p.prop('mailbox', x0 + 10, 31, 'south')
    p.webs(0.04)
    p.undergrowth(0.5, 0.15)
    p.entry = (x0 + 7, 1, front + 1)
    return p


SPLIT_G = ["##%%%%###      ##%%%%%##", "#BBBBBBB#      #KKKKKKK#", "%BBBBBBB#      #KKKKKKK%", "%BBBBBBB#      #KKKKKKK%", "#BBBBBBB##!!!!##KKKKKKK#", "######D##CCCCCC#KKKKKKK#", "#HHH#CCC#CCCCCCOLLLLLLL#",
           "-HHHDCCCOCCCCCCOLLLLLLL%", "#HHH#CCCOCCCCCC#LLLLLLL%", "#HHH#CCC#CCCCCC#LLLLLLL%", "######D##!!D!!!#LLLLLLL#", "#QQQQQQQ#      #LLLLLLL#", "%QQQQQQQ#      #LLLLLLL#", "%QQQQQQQ#      ##!!!!!##",
           "#QQQQQQQ#", "#QQQQQQQ#", "##%%%%%##"]


def split_house(name, seed, mood, vehicle, hurt):
    p = Home(name, seed)
    x0, z0 = 4, 6

    def ext(x, dy, z):
        if dy == 0:
            return 'polished_andesite'
        if x >= x0 + 15:
            return 'gray_terracotta' if dy > 1 else 'mud_bricks'
        return 'mud_bricks' if dy <= 1 or x <= x0 + 8 else 'stripped_dark_oak_wood'
    p.plan(0, 5, x0, z0, SPLIT_G, ext, floor='oak_planks', inner='white_concrete', floors={'C': 'polished_andesite', 'H': 'cyan_terracotta', 'K': 'smooth_stone'}, front='oak_door', door='birch_door')
    chars = p.outer[-1][3]
    p.lid(chars, 5, 'smooth_stone')
    for (x, z) in p.outer[-1][2]:
        if x0 + 9 <= x <= x0 + 14:
            p.slab(x, 6, z, 'smooth_stone_slab')
    wings = [(x0, x0 + 8, z0, z0 + 16, 'mud_bricks', -1), (x0 + 15, x0 + 23, z0, z0 + 13, 'gray_terracotta', 1)]
    for a, b, za, zb, wall, way in wings:
        for x in range(a - 1, b + 2):
            k = (b + 1 - x) if way < 0 else (x - (a - 1))
            for z in range(za - 1, zb + 2):
                y = 6 + k // 2
                p.slab(x, y, z, 'deepslate_tile_slab', 'top' if k % 2 else 'bottom')
                if k % 2 == 0 and k and a <= x <= b and za <= z <= zb:
                    p.slab(x, y - 1, z, 'deepslate_tile_slab', 'top')
            if a <= x <= b:
                cols = range(za, zb + 1) if x in (a, b) else (za, zb)
                for z in cols:
                    for y in range(6, 6 + k // 2):
                        p.set(x, y, z, wall)
                    if k % 2 and p.get(x, 6 + k // 2 - 1, z) is None:
                        p.set(x, 5 + k // 2, z, wall)
    for x in range(x0 + 9, x0 + 15):
        for z in range(z0 + 11, z0 + 17):
            p.set(x, 0, z, p.R.choice(['polished_andesite', 'polished_andesite', 'andesite', 'stone_bricks']))
    p.strip(x0 + 11, z0 + 17, x0 + 12, 33, ['polished_andesite', 'gravel', 'andesite'], 0.9)
    p.strip(x0 + 18, z0 + 14, x0 + 21, 33, ['gravel', 'gravel', 'andesite', 'coarse_dirt'], 0.9)
    p.lawn()
    p.furnish(mood)
    if vehicle:
        car(p, vehicle, x0 + 19, z0 + 18, 'south' if seed % 2 and False else 'north')
    if hurt == 'fire':
        def hot(x, z):
            return x >= x0 + 14 and z <= z0 + 9
        swap = {'gray_terracotta': 'black_terracotta', 'white_concrete': 'black_terracotta', 'oak_planks': 'blackstone', 'smooth_stone': 'cobbled_deepslate', 'mud_bricks': 'black_terracotta'}
        for (x, y, z), (n, pr) in list(p.blocks.items()):
            if hot(x, z) and n in swap and p.chance(0.8):
                p.blocks[(x, y, z)] = (swap[n], {})
            elif hot(x, z) and n in GLASS:
                p.set(x, y, z, None)
            elif hot(x, z) and y in (1, 2) and n.split(':')[-1] in ('wooden_table', 'wooden_chair', 'trash_bin') and p.chance(0.6):
                p.set(x, y, z, None)
        p.collapse(x0 + 20, 8, z0 + 3, 4.5, 4, 4.5, floor=1)
        for room in p.rooms:
            if room.kind == 'K':
                for x, z in sorted(room.cells):
                    if not p.taken(room, x, z) and p.chance(0.15) and (x, z) not in p.no_furniture:
                        p.mod('debris', x, 1, z, p.R.choice(HORIZ))
    elif hurt == 'roof':
        p.collapse(x0 + 3, 9, z0 + 14, 4, 4.5, 3.5, floor=1)
    p.shatter(0.35 if hurt else 0.12)
    p.prop('large_planter', x0 + 9, z0 + 14, 'east')
    p.prop('large_planter', x0 + 14, z0 + 14, 'west')
    p.prop('wooden_bench', x0 + 9, z0 + 12, 'east')
    p.prop('mailbox', x0 + 14, 31, 'south')
    p.prop('dumpster', x0 + 16, 30, 'south')
    p.mod('basketball_hoop', x0 + 24, 1, 24, 'west') if p.chance(0.8) and not vehicle else None
    for x in range(11, 18):
        for z in range(2, 6):
            p.set(x, 0, z, 'gravel' if p.chance(0.8) else 'stone')
    p.prop('wooden_table', 14, 4)
    p.prop('folding_chair', 13, 4, 'east')
    p.prop('folding_chair', 15, 4, 'west')
    p.fence('oak_fence', [], 0.6, 'nw')
    for x, z in ((30, 4), (3, 29), (30, 29)):
        p.tree(x, z, p.R.randint(4, 6), leaves=p.R.choice(['birch_leaves', 'oak_leaves']), log='birch_log')
    for x, z in ((2, 26), (8, 26), (18, 24), (30, 12), (2, 12)):
        p.bush(x, z)
    if mood == 'siege':
        p.board(0.5)
    p.ivy(0.025)
    p.webs(0.03)
    p.undergrowth(0.35)
    p.entry = (x0 + 11, 1, z0 + 11)
    return p


DESIGNS = [
    ('brick_house', brick_house, [('looted', 'hatchback_stripped', 'corner'), ('evac', 'garage', None), ('siege', None, 'roof')]),
    ('wooden_house', wooden_house, [('wild', 'hatchback_overgrown', 'tree'), ('quiet', None, 'roof'), ('looted', 'offroad_tan', None)]),
    ('plaster_house', plaster_house, [('looted', 'sedan_crashed', 'corner'), ('evac', None, None), ('siege', 'suv_black', 'wall')]),
    ('frame_house', frame_house, [('siege', 'offroad_tan', None), ('quiet', None, 'roof'), ('wild', 'hatchback_overgrown', None)]),
    ('split_house', split_house, [('looted', 'sedan_burnt', 'fire'), ('evac', 'taxi', None), ('quiet', None, 'roof')]),
]


def build_all(only=None):
    elements = []
    for d, (name, fn, variants) in enumerate(DESIGNS):
        for v, (mood, vehicle, hurt) in enumerate(variants):
            path = name if v == 0 else '%s_%d' % (name, v)
            elements.append({'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element', 'location': 'deadmeridian:house/' + path,
                                                      'processors': 'deadmeridian:house', 'projection': 'rigid'}})
            if only and only not in path:
                continue
            p = fn(path, 5200 + d * 100 + v * 7, mood, vehicle, hurt)
            report = p.deliver()
            c = report.pop('count')
            cars = sorted({n for n in c if n in ('sedan_blue', 'sedan_crashed', 'sedan_burnt', 'hatchback_stripped', 'hatchback_overgrown', 'suv_black', 'taxi', 'offroad_tan')})
            print(path, report, cars, 'kinds', len(c), {k: c[k] for k in ('sofa', 'lcd_tv', 'broken_lcd_tv', 'bathtub', 'toilet', 'fridge', 'stove', 'wardrobe', 'wooden_barricade', 'ceiling_lamp', 'flickering_lamp')})
            os.makedirs(PREV, exist_ok=True)
            p.render(os.path.join(PREV, path + '_a.png'), yaw=-30, pitch=32, scale=14, size=(800, 680))
            for i, y in enumerate((3, 8)):
                s = Struct(SX, SY, SZ)
                s.blocks = {k: b for k, b in p.blocks.items() if k[1] <= y}
                s.render(os.path.join(PREV, '%s_cut%d.png' % (path, i)), yaw=0, pitch=65, scale=20, size=(800, 800))
    pool = os.path.join(BUILDINGS_DATA, 'worldgen/template_pool/house/start.json')
    json.dump({'fallback': 'minecraft:empty', 'elements': elements}, open(pool, 'w'), indent=2)
    base = json.load(open(os.path.join(BUILDINGS_DATA, 'worldgen/processor_list/storage_barrels.json')))
    rules = [{'input_predicate': {'predicate_type': 'minecraft:random_block_match', 'block': 'deadmeridian:' + n, 'probability': q},
              'location_predicate': {'predicate_type': 'minecraft:always_true'}, 'output_state': {'Name': 'minecraft:air'}}
             for n, q in (('scattered_papers', 0.45), ('debris', 0.4), ('blood_pool', 0.5), ('shell_casings', 0.5), ('broken_glass', 0.4))]
    rules.append({'input_predicate': {'predicate_type': 'minecraft:random_block_match', 'block': 'minecraft:cobweb', 'probability': 0.5},
                  'location_predicate': {'predicate_type': 'minecraft:always_true'}, 'output_state': {'Name': 'minecraft:air'}})
    base['processors'].append({'processor_type': 'minecraft:rule', 'rules': rules})
    json.dump(base, open(os.path.join(BUILDINGS_DATA, 'worldgen/processor_list/house.json'), 'w'), indent=2)


if __name__ == '__main__':
    build_all(sys.argv[1] if len(sys.argv) > 1 else None)
