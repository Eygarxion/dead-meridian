import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from refit import load
from kit import DATA

PATH = os.path.join(DATA, 'structure', 'gas_station.nbt')
TALL = ('deadmeridian:store_shelf', 'deadmeridian:fridge', 'deadmeridian:vending_machine')
FLOOR = TALL + tuple('deadmeridian:' + n for n in ('broken_glass', 'scattered_papers', 'debris', 'blood_pool', 'cash_register', 'trash_bin', 'traffic_cone', 'spiked_barrel'))


def main():
    s = load(PATH)
    for z in (12, 16, 20):
        for x in range(4, 14):
            name = s.get(x, 1, z) or 'air'
            if name.startswith('spruce_'):
                s.set(x, 1, z, 'air')
    moved = 0
    for _ in range(4):
        for (x, y, z), (name, props) in sorted(s.blocks.items(), key=lambda kv: kv[0][1]):
            if name not in FLOOR or y <= 1:
                continue
            if name in TALL and props.get('half') == 'upper':
                continue
            if (s.get(x, y - 1, z) or 'air') != 'air':
                continue
            if name in TALL:
                upper = s.blocks.get((x, y + 1, z))
                s.set(x, y, z, 'air')
                s.set(x, y + 1, z, 'air')
                s.blocks[(x, y - 1, z)] = (name, props)
                if upper:
                    s.blocks[(x, y, z)] = upper
            else:
                s.set(x, y, z, 'air')
                s.blocks[(x, y - 1, z)] = (name, props)
            moved += 1
    for (x, y, z), (name, props) in list(s.blocks.items()):
        if name == 'chest' and y == 1:
            for dy in (1, 2):
                if (s.get(x, y + dy, z) or '') == 'deadmeridian:store_shelf':
                    s.set(x, y + dy, z, 'air')
    for x in range(19, 25):
        for z in (30, 31):
            for y in (1, 2, 3):
                s.set(x, y, z, 'air')
    s.vehicle('sedan_burnt', 22, 1, 29, 'south')
    print('moved', moved)
    s.save(PATH, finish=False)
    s.render('/home/claude/prev/gas_station_refit2.png', yaw=-30, pitch=40)


if __name__ == '__main__':
    main()
