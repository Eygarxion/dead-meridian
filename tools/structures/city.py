import contextlib
import io
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
import city_church
import city_core
import city_full
import city_mid
import city_outer
from city_lib import write_loot
from kit import ROOT

BUILDERS = (city_core.PLAZA + city_core.CORE + city_full.MID_FULL + [city_church.church] + city_mid.MID_HALF + city_mid.MID_QUAD
            + city_outer.OUTER_QUAD + city_outer.OUTER_FULL)
SIZES = {'plaza': (36, 36), 'core': (36, 36), 'outer_full': (36, 36), 'half': (18, 36), 'quad': (18, 18)}


def catalog():
    source = open(os.path.join(ROOT, 'src/com/eygarxion/deadmeridian/world/city/CityCatalog.java')).read()
    return set(re.findall(r'entry\("([a-z_/]+)"', source))


def expected_size(path, builder):
    if builder in city_mid.MID_HALF:
        return SIZES['half']
    if builder in city_mid.MID_QUAD + city_outer.OUTER_QUAD:
        return SIZES['quad']
    return SIZES['core']


def build_all(names=(), preview=False):
    built = set()
    for builder in BUILDERS:
        if names and builder.__name__ not in names:
            continue
        p = builder()
        sx, _, sz = p.size
        if (sx, sz) != expected_size(p.path, builder):
            raise SystemExit('%s has size %s' % (p.path, p.size))
        with contextlib.redirect_stdout(io.StringIO()):
            count = p.write(preview=preview)
        built.add(p.path[len('city/'):])
        print('%-32s %6d blocks %4d states' % (p.path, count[0], count[1]))
    missing = catalog() - {p for p in built} - ({''} if names else set())
    if not names and missing:
        raise SystemExit('catalog templates without a builder: %s' % sorted(missing))
    write_loot()
    return built


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    build_all(args, preview='--preview' in sys.argv)
