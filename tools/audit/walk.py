import collections
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'structures'))
import decor
import reconnect
import shapes

VALUABLE = ('iron_block', 'gold_block', 'diamond_block', 'emerald_block', 'netherite_block', 'coal_block', 'copper_block', 'redstone_block', 'lapis_block')
PASS_SUFFIX = ('_door', '_carpet', '_sign', '_button', '_pressure_plate', '_sapling', 'torch')
PASS = {'air', 'cave_air', 'short_grass', 'tall_grass', 'fern', 'vine', 'cobweb', 'dead_bush', 'moss_carpet', 'ladder', 'poppy', 'dandelion', 'azure_bluet',
        'oxeye_daisy', 'hanging_roots', 'lever', 'rail', 'light'}
PASS_MOD = {'emergency_lamp', 'wall_light', 'level_sign_1', 'level_sign_2', 'level_sign_3', 'blood_pool', 'blood_splatter', 'broken_glass', 'scattered_papers', 'shell_casings', 'dead_leaves', 'debris', 'ceiling_lamp', 'flickering_lamp',
            'wooden_barricade', 'barbed_wire', 'security_camera', 'tally_marks', 'biohazard_sign', 'radiation_sign', 'keycard_reader',
            'data_terminal', 'info_screen', 'info_screen_broken', 'cold_wall_light', 'service_panel', 'subject_platform'}


def passable(block):
    if block is None:
        return True
    s = shapes.short(block[0])
    if block[0].startswith('deadmeridian:'):
        return s in PASS_MOD or s.startswith(('poster_', 'banner_', 'blood_writing', 'sign_', 'corpse_', 'body_bag'))
    return s in PASS or s.endswith(PASS_SUFFIX)


def stands(block):
    if block is None:
        return False
    s = shapes.short(block[0])
    return shapes.full_cube(block[0], block[1]) or s.endswith(('_stairs', '_slab')) or block[0].startswith('deadmeridian:container_')


def reach(blocks, start):
    seen = {start}
    queue = collections.deque([start])
    while queue:
        x, y, z = queue.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for dy in (1, 0, -1, -2, -3):
                n = (x + dx, y + dy, z + dz)
                if n in seen or not stands(blocks.get((n[0], n[1] - 1, n[2]))):
                    continue
                if not (passable(blocks.get(n)) and passable(blocks.get((n[0], n[1] + 1, n[2])))):
                    continue
                if dy == 1 and not passable(blocks.get((x, y + 2, z))):
                    continue
                if dy < 0 and not all(passable(blocks.get((n[0], yy, n[2]))) for yy in range(n[1], y + 2)):
                    continue
                seen.add(n)
                queue.append(n)
                break
    return seen


def main():
    path = sys.argv[1]
    start = tuple(int(v) for v in sys.argv[2].split(','))
    root, states, blocks, index = reconnect.read(path)
    blocks = {k: v for k, v in blocks.items() if v[0] != 'air'}
    seen = reach(blocks, start)
    by_level = collections.Counter(y for _, y, _ in seen)
    floors = sorted(y for y, n in by_level.items() if n >= 40)
    print('reachable walkable cells per level:', {y: by_level[y] for y in floors})
    heights = {}
    for y in floors:
        clear = collections.Counter()
        for x, yy, z in seen:
            if yy != y:
                continue
            h = 0
            while h < 20 and passable(blocks.get((x, y + h, z))):
                h += 1
            clear[h] += 1
        heights[y] = clear.most_common(1)[0][0]
    print('typical clear height per level:', heights)
    names = collections.Counter(shapes.short(b[0]) for b in blocks.values())
    print('valuable blocks:', {n: c for n, c in names.items() if n in VALUABLE or n in ('iron_bars', 'chain', 'iron_door', 'anvil', 'hopper')})
    print('connection issues:', len(shapes.audit(blocks)), 'decor issues:', collections.Counter((n, w) for _, n, w, _, _ in decor.problems(blocks)).most_common(8))
    print('blocks', len(blocks), 'mod decor', sum(1 for b in blocks.values() if b[0].startswith('deadmeridian:')))


if __name__ == '__main__':
    main()
