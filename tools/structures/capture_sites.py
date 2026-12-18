import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from region import World
from kit import B, DATA

REGION = '/mnt/user-data/uploads/Kiyamet Dev/saves/Yeni Dünya/region'
SITES = {
    'school': ((-23, -61, 168), (64, 18, 56), 'deadmeridian:chests/school', 31),
    'military_base': ((184, -61, 168), (64, 20, 60), 'deadmeridian:chests/military_base', 32),
    'radio_tower': ((312, -61, 168), (50, 58, 44), 'deadmeridian:chests/radio_tower', 33),
}
CONTAINERS = ('chest', 'trapped_chest', 'barrel')


def capture(world, name):
    (X0, Y0, Z0), (sx, sy, sz), loot, seed = SITES[name]
    s = B(sx, sy, sz, seed)
    for x in range(sx):
        for y in range(sy):
            for z in range(sz):
                block, props = world.block(X0 + x, Y0 + y, Z0 + z)
                short = block[10:] if block.startswith('minecraft:') else block
                s.blocks[(x, y, z)] = (short, dict(props))
                if short in CONTAINERS:
                    be = world.block_entity(X0 + x, Y0 + y, Z0 + z) or {}
                    s.nbt[(x, y, z)] = {'id': 'minecraft:' + short, 'LootTable': be.get('LootTable', loot)}
    return s


if __name__ == '__main__':
    world = World(REGION)
    for name in sys.argv[1:] or list(SITES):
        s = capture(world, name)
        s.finish()
        n = s.save(os.path.join(DATA, 'structure', name + '.nbt'), finish=False)
        print(name, n)
        s.preview(name)
