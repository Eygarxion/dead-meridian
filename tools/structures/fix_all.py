import glob
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from refit import load
from kit import DATA, BUILDINGS_DATA


def main():
    total = [0, 0, 0]
    for path in sorted(glob.glob(os.path.join(DATA, 'structure', '**', '*.nbt'), recursive=True) + glob.glob(os.path.join(BUILDINGS_DATA, 'structure', '**', '*.nbt'), recursive=True)):
        s = load(path)
        a = s.orient_barbed()
        b = s.face_monitors()
        c = s.connect_fences()
        if a or b or c:
            s.save(path, finish=False)
            total[0] += a
            total[1] += b
            total[2] += c
    print('barbed', total[0], 'monitors', total[1], 'fences', total[2])


if __name__ == '__main__':
    main()
