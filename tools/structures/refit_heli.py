import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from refit import load
from kit import DATA

PATH = os.path.join(DATA, 'structure', 'military_base.nbt')


def main():
    s = load(PATH)
    for x in range(43, 53):
        for z in range(20, 25):
            for y in range(1, 4):
                s.set(x, y, z, 'air')
    s.vehicle('helicopter_wreck', 51, 1, 22, 'east')
    for name, x, z in (('debris', 42, 21), ('debris', 47, 25), ('scattered_papers', 43, 24), ('broken_glass', 52, 20)):
        if (s.get(x, 1, z) or 'air') == 'air' and s.get(x, 0, z):
            s.mod(name, x, 1, z, 'north')
    s.save(PATH, finish=False)


if __name__ == '__main__':
    main()
