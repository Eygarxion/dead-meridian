import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from refit import load
from kit import DATA

PATH = os.path.join(DATA, 'structure', 'gas_station.nbt')


def free(s, x, y, z, h=1):
    return all((s.get(x, y + i, z) or 'air') == 'air' for i in range(h))


def main():
    s = load(PATH)
    for z in (12, 16, 20):
        for x in range(5, 13):
            s.set(x, 2, z, 'air')
            s.set(x, 3, z, 'air')
            s.mod('store_shelf', x, 2, z, 'south', half='lower')
            s.mod('store_shelf', x, 3, z, 'south', half='upper')
    for x in range(6, 12):
        if free(s, x, 2, 9, 2):
            s.mod('fridge', x, 2, 9, 'south', half='lower')
            s.mod('fridge', x, 3, 9, 'south', half='upper')
    if free(s, 14, 2, 22, 2):
        s.mod('vending_machine', 14, 2, 22, 'west', half='lower')
        s.mod('vending_machine', 14, 3, 22, 'west', half='upper')
    for x in (13, 14):
        if free(s, x, 2, 27, 2):
            s.mod('store_shelf', x, 2, 27, 'north', half='lower')
            s.mod('store_shelf', x, 3, 27, 'north', half='upper')
    decals = [('broken_glass', 14, 11), ('broken_glass', 14, 15), ('broken_glass', 13, 22), ('scattered_papers', 11, 25), ('scattered_papers', 9, 18),
              ('debris', 5, 14), ('blood_pool', 8, 23), ('debris', 13, 18), ('scattered_papers', 6, 10)]
    for name, x, z in decals:
        if free(s, x, 2, z):
            s.mod(name, x, 2, z, 'north')
    for x, z, f in ((1, 14, 'east'), (1, 22, 'east')):
        if free(s, x, 1, z) and s.get(x, 0, z):
            s.mod('trash_bin', x, 1, z, f)
    s.save(PATH)
    s.render('/home/claude/prev/gas_station_refit.png', yaw=-30, pitch=40)


if __name__ == '__main__':
    main()
