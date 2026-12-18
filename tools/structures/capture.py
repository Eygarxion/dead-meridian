import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from region import World
from lib import Struct

DOORS = ('minecraft:iron_door', 'minecraft:oak_door', 'minecraft:spruce_door')
OPPOSITE = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
STEP = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0)}


def capture(region_dir, origin, size, loot_table, store_box):
    W = World(region_dir)
    X0, Y0, Z0 = origin
    sx, sy, sz = size
    S = Struct(sx, sy, sz)
    chests = {}
    for x in range(sx):
        for y in range(sy):
            for z in range(sz):
                name, props = W.block(X0 + x, Y0 + y, Z0 + z)
                S.blocks[(x, y, z)] = (name.replace('minecraft:', '') if name.startswith('minecraft:') else name, dict(props))
                if name in ('minecraft:chest', 'minecraft:barrel', 'minecraft:trapped_chest'):
                    chests[(x, y, z)] = name
    placed = [p for p, (n, _) in S.blocks.items() if n == 'deadmeridian:wooden_barricade']
    x0, x1, z0, z1 = store_box
    candidates = set(placed)
    for (x, y, z), (name, props) in list(S.blocks.items()):
        on_wall = (x in (x0, x1) and z0 <= z <= z1) or (z in (z0, z1) and x0 <= x <= x1)
        if not on_wall or y < 1 or name not in ('glass_pane',) + tuple(d.replace('minecraft:', '') for d in DOORS):
            continue
        for face, (dx, dy, dz) in STEP.items():
            nx, nz = x + dx, z + dz
            if x0 < nx < x1 and z0 < nz < z1 and S.blocks.get((nx, y, nz), ('air', {}))[0] == 'air':
                S.blocks[(nx, y, nz)] = ('deadmeridian:wooden_barricade', {'facing': face})
                candidates.add((nx, y, nz))
    return S, chests, len(placed), len(candidates)
