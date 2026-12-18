import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import kit
import reconnect
from arch import Grid, Site
from city_lib import car
from houses2 import Home
from kit import BUILDINGS_DATA, COLORS, HORIZ, PREV, Struct, full

SX, SY, SZ = 46, 14, 36
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base', 'gas_station.nbt')
PLANTS = {'short_grass', 'tall_grass', 'fern', 'poppy', 'dandelion', 'dead_bush', 'moss_carpet', 'deadmeridian:traffic_cone', 'deadmeridian:debris', 'deadmeridian:spiked_barrel'}
PLAN = ['sssss#HHH#SSS'] * 3 + ['sssss##D##SSS', '##D###SSSSSSS'] + ['__SSSSSSSSSSS'] * 13 + ['##SSSSSSSSSSS']
COLORS.update({'deadmeridian:fuel_pump': (190, 50, 46), 'deadmeridian:fuel_pump_broken': (140, 70, 56), 'deadmeridian:store_shelf': (150, 154, 158), 'deadmeridian:sign_fuel': (200, 30, 30),
               'deadmeridian:price_board': (30, 30, 34), 'deadmeridian:vending_machine': (172, 34, 30), 'deadmeridian:dumpster': (40, 84, 52), 'deadmeridian:food_counter': (200, 180, 140),
               'deadmeridian:shopping_cart': (176, 180, 184), 'deadmeridian:cash_register': (40, 40, 42), 'light_blue_stained_glass_pane': (130, 180, 210)})


class Station(Home):
    def __init__(self, name, seed):
        Site.__init__(self, name, SX, SY, SZ, seed)
        self.loot = 'deadmeridian:chests/gas_station'
        self.mask, self.outer, self.windows, self.boards, self.chests = set(), [], [], [], 0
        for pos, (n, props) in reconnect.read(BASE)[2].items():
            n = n.replace('minecraft:', '')
            if n not in ('air', 'cave_air'):
                self.blocks[pos] = (n, dict(props))

    def clear(self, x0, y0, z0, x1, y1, z1, keep=()):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                for z in range(z0, z1 + 1):
                    if self.get(x, y, z) not in keep:
                        self.set(x, y, z, None)

    def park(self, name, x, z, facing):
        W, H, L = kit.VEHICLE_SIZES[name]
        cells = [(x + ox, z + oz) for k in range(L) for i in range(W)
                 for ox, oz in [kit.turn(facing, i - (W - 1) // 2, k)]]
        for cx, cz in cells:
            for y in range(1, H + 1):
                if self.get(cx, y, cz) in PLANTS:
                    self.set(cx, y, cz, None)
        return car(self, name, x, z, facing)

    def deliver(self):
        self.finish(verbose=False)
        report = self.check()
        report['count'] = collections.Counter(n[13:] for n, _ in self.blocks.values() if n.startswith('deadmeridian:'))
        report['chests'] = sum(1 for n, _ in self.blocks.values() if n == 'chest')
        report['loot'] = sum(1 for k in self.nbt if self.get(*k) == 'chest')
        for x in range(SX):
            for z in range(SZ):
                for y in range(1, SY):
                    if self.get(x, y, z) is None:
                        self.set(x, y, z, 'air')
        Struct.save(self, os.path.join(BUILDINGS_DATA, 'structure', self.path + '.nbt'))
        return report


def market(p, mood):
    floor = {(x, z): p.blocks[(x, 0, z)] for x in range(3, 16) for z in range(9, 28)}
    for x in range(3, 16):
        for z in range(9, 28):
            for y in range(1, 6):
                if not (x == 15 and z > 13 and p.get(x, y, z) == 'deadmeridian:wooden_barricade'):
                    p.set(x, y, z, None)
    for z in range(17, 21):
        for y in range(1, 6):
            p.set(15, y, z, None)
    g = Grid(13, 19)
    for r, row in enumerate(PLAN):
        g.rows[r] = list(row)
    p.storey(0, 6, 3, 9, g, wall='white_concrete', door='birch_door')
    for (x, z), b in floor.items():
        p.blocks[(x, 0, z)] = b
    shop = max((r for r in p.rooms if r.kind == 'S'), key=lambda r: len(r.cells))
    shop.doors += 1
    shop.clear |= {(x, z) for x in (13, 14, 15) for z in (18, 19)}
    p.no_furniture |= shop.clear
    stock = next(r for r in p.rooms if r.kind == 's')
    stock.clear.add((3, 12))
    p.no_furniture.add((3, 12))
    fridges = p.R.sample(range(15, 26), 4)
    for z in range(14, 27):
        for x in (3, 4):
            p.set(x, 3, z, 'white_concrete')
            p.set(x, 4, z, 'red_concrete' if x == 4 else 'white_concrete')
        if z in fridges:
            for y in (1, 2):
                p.set(3, y, z, 'white_concrete')
            p.tall('fridge', 4, 1, z, 'east')
        else:
            if p.chance(0.85):
                p.tall('store_shelf', 3, 1, z, 'east')
            for y in (1, 2):
                if p.chance(0.72 if mood != 'siege' else 0.5):
                    p.set(4, y, z, 'light_blue_stained_glass_pane')
    gone = {'looted': 0.12, 'evac': 0.06, 'siege': 0.18}[mood]
    for z0, x1 in ((15, 11), (19, 11), (23, 9)):
        for z, f in ((z0, 'north'), (z0 + 1, 'south')):
            for x in range(7, x1 + 1):
                if p.chance(gone):
                    if p.chance(0.6):
                        p.mod('debris', x, 1, z, p.R.choice(HORIZ))
                    continue
                p.tall('store_shelf', x, 1, z, f)
                p.keep |= {(x, 1, z), (x, 2, z)}
    p.set(9, 1, 16, None)
    p.set(9, 2, 16, None)
    p.chest(9, 1, 16, 'south', p.loot)
    for x, z in ((12, 24), (13, 24), (14, 24), (12, 25), (12, 26), (12, 27)):
        p.set(x, 1, z, 'smooth_quartz')
        p.no_furniture.add((x, z))
    p.mod('cash_register', 13, 2, 24, 'south')
    if p.chance(0.7):
        p.mod('food_containers', 12, 2, 26, 'west')
    p.mod('scattered_papers', 14, 2, 24, 'south')
    for x in (14, 15):
        p.tall('store_shelf', x, 1, 27, 'north')
    p.chest(13, 1, 27, 'north', p.loot)
    p.no_furniture |= {(x, z) for x in (13, 14, 15) for z in (24, 25, 26)}
    p.mod('security_camera', 15, 5, 22, 'west')
    p.mod('trash_bin', 5, 1, 27, 'north')
    for x in (6, 7, 8):
        p.mod('food_counter', x, 1, 27, 'north')
    p.tall('vending_machine', 9, 1, 27, 'north')
    p.tall('vending_machine', 10, 1, 27, 'north')
    p.mod('arcade_cabinet_' + {'looted': 'red', 'evac': 'teal', 'siege': 'yellow'}[mood], 13, 1, 9, 'south')
    p.mod('claw_machine', 15, 1, 9, 'south')
    p.mod('newspaper_box', 15, 1, 13, 'west')
    p.mod('trash_bin', 13, 1, 12, 'east')
    p.run(stock, ['store_shelf', 'store_shelf', 'store_shelf']) or p.run(stock, ['store_shelf', 'store_shelf'])
    p.run(stock, ['chest'])
    p.some(stock, ['locker', 'water_jugs', 'trash_bin'], 2)
    wc = next(r for r in p.rooms if r.kind == 'H')
    p.run(wc, ['toilet'])
    p.run(wc, ['kitchen_sink'])
    for x in (6, 10, 14):
        for z in (14, 18, 22, 26):
            if p.get(x, 5, z) is None and full(p.get(x, 6, z)):
                p.lamp(x, 5, z, flicker=p.chance(0.5))
    for x, z in ((5, 11), (10, 10), (14, 10)):
        p.lamp(x, 5, z, flicker=True)
    carts = 0
    cells = sorted(shop.cells)
    p.R.shuffle(cells)
    pool = {'looted': ['scattered_papers', 'debris', 'broken_glass', 'food_containers'], 'evac': ['scattered_papers', 'dead_leaves'],
            'siege': ['shell_casings', 'blood_pool', 'broken_glass', 'debris']}[mood]
    n = 0
    for x, z in cells:
        if (x, z) in p.no_furniture or p.taken(shop, x, z) or not full(p.get(x, 0, z)):
            continue
        if carts < 2 and x > 11 and z < 24 and p.fits(shop, [(x, z)]):
            p.mod('shopping_cart', x, 1, z, p.R.choice(HORIZ))
            carts += 1
        elif n < 9:
            name = p.R.choice(pool)
            if name != 'food_containers' or p.fits(shop, [(x, z)]):
                p.mod(name, x, 1, z, p.R.choice(HORIZ))
                n += 1
    if mood == 'siege':
        for z in (15, 16, 21, 22):
            if p.get(14, 1, z) is None:
                p.mod('sandbag', 14, 1, z, 'east')
        p.mod('corpse_bitten', 14, 1, 26, 'north')


def station(name, seed, mood, broken, cars):
    p = Station(name, seed)
    if cars is not None:
        for pos in [k for k, (n, _) in p.blocks.items() if n in ('deadmeridian:sedan_burnt', 'deadmeridian:sedan_crashed')]:
            p.set(*pos, None)
    market(p, mood)
    k = 0
    for cx in (26, 34):
        for z in (15, 20):
            p.clear(cx - 1, 1, z, cx + 2, 3, z, keep=('vine',))
            for x, f in ((cx, 'west'), (cx + 1, 'east')):
                for y in (1, 2, 3):
                    p.set(x, y, z, None)
                if k not in broken[1]:
                    p.tall('fuel_pump_broken' if k in broken[0] else 'fuel_pump', x, 1, z, f)
                else:
                    p.slab(x, 1, z, 'smooth_stone_slab')
                    p.mod('debris', x, 2, z, f)
                    p.set(x, 2, z, None)
                k += 1
        p.set(cx, 1, 17, None)
        p.mod('trash_bin', cx, 1, 17, 'west')
    for (x, y, z), (n, _) in list(p.blocks.items()):
        if n == 'white_stained_glass' and y == 6 and x >= 23 and p.get(x, 5, z) is None and p.chance(0.75):
            p.lamp(x, 5, z, flicker=p.chance(0.5))
    done = {}
    for x in (31, 33, 29, 35):
        if p.mount('sign_fuel', x, 7, 4, 'north'):
            done['north'] = x
            break
    for z in (14, 16, 12, 21):
        if p.mount('sign_fuel', 41, 7, z, 'east'):
            done['east'] = z
            break
    for z in (18, 17, 19):
        for y in (6, 7):
            if 'shop' not in done and p.mount('sign_fuel', 18, y, z, 'east'):
                done['shop'] = (z, y)
    for side, z in (('north', 1), ('south', 3)):
        for x in (42, 43):
            for y in (8, 9, 10, 11):
                if 'price' + side not in done and p.mount('price_board', x, y, z, side):
                    done['price' + side] = (x, y)
    p.clear(0, 1, 3, 1, 2, 5)
    p.mod('dumpster', 0, 1, 3, 'south') if False else p.mod('dumpster', 0, 1, 4, 'north')
    if p.get(17, 1, 22) is None:
        p.mod('newspaper_box', 17, 1, 22, 'east')
    for x, z in ((25, 16), (33, 21)):
        if p.get(x, 1, z) in PLANTS | {None}:
            p.mod('jerry_can', x, 1, z, 'north')
    parked = [c for c in cars or [] if p.park(*c)]
    p.entry = (18, 1, 18)
    return p, done, parked


VARIANTS = [
    ('gas_station', 6100, 'looted', ((1, 6), ()), None),
    ('gas_station_1', 6107, 'evac', ((4,), ()), [('taxi', 30, 13, 'north'), ('suv_black', 22, 19, 'north'), ('hatchback_stripped', 30, 18, 'north')]),
    ('gas_station_2', 6114, 'siege', ((0, 3, 7), ()), [('offroad_flipped', 30, 19, 'east'), ('truck_cab', 31, 28, 'north'), ('sedan_burnt', 22, 12, 'north')]),
]


def build_all():
    elements = []
    for name, seed, mood, broken, cars in VARIANTS:
        p, done, parked = station(name, seed, mood, broken, cars)
        report = p.deliver()
        c = report.pop('count')
        print(name, report, done, [x[0] for x in parked], {k: c[k] for k in ('fuel_pump', 'fuel_pump_broken', 'store_shelf', 'fridge', 'wooden_barricade', 'cash_register', 'food_counter', 'arcade_cabinet_red', 'claw_machine', 'sign_fuel', 'price_board', 'dumpster', 'ceiling_lamp', 'flickering_lamp', 'shopping_cart', 'toilet')})
        elements.append({'weight': 1, 'element': {'element_type': 'minecraft:single_pool_element', 'location': 'deadmeridian:' + name, 'processors': 'deadmeridian:gas_station', 'projection': 'rigid'}})
        os.makedirs(PREV, exist_ok=True)
        p.render(os.path.join(PREV, name + '_a.png'), yaw=-30, pitch=32, scale=14, size=(800, 800))
        p.render(os.path.join(PREV, name + '_b.png'), yaw=60, pitch=25, scale=14, size=(800, 800))
        s = Struct(17, 6, 30)
        s.blocks = {(x - 1, y, z): b for (x, y, z), b in p.blocks.items() if y <= 3 and x <= 17 and z <= 29 and not (y == 3 and x < 5)}
        s.render(os.path.join(PREV, name + '_in.png'), yaw=90, pitch=60, scale=26, size=(800, 800))
    json.dump({'fallback': 'minecraft:empty', 'elements': elements}, open(os.path.join(BUILDINGS_DATA, 'worldgen/template_pool/gas_station/start.json'), 'w'), indent=2)


if __name__ == '__main__':
    build_all()
