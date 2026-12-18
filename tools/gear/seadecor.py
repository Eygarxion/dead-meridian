import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mats as M
import decor as D
import fairdecor as FD
from core import Box
from blocks import ASSETS, DATA, write

paint = FD.paint
metal = FD.metal

ORANGE = (222, 104, 36)
WHITE = (226, 224, 214)
ROPE = (176, 150, 104)
RED = (158, 46, 38)


def life_ring():
    o = paint(ORANGE, 9101, chip=0.25, rust=0.08)
    w = paint(WHITE, 9102, chip=0.2, rust=0.1)
    return [Box((5, 12.5, 13.6), (11, 15, 16), o), Box((5, 1, 13.6), (11, 3.5, 16), o), Box((1, 5, 13.6), (3.5, 11, 16), o), Box((12.5, 5, 13.6), (15, 11, 16), o),
            Box((2.5, 10.5, 13.6), (5.5, 13.5, 16), w), Box((10.5, 10.5, 13.6), (13.5, 13.5, 16), w), Box((2.5, 2.5, 13.6), (5.5, 5.5, 16), w), Box((10.5, 2.5, 13.6), (13.5, 5.5, 16), w),
            Box((7.4, 15, 15.2), (8.6, 16, 16), metal(9103, dark=True))]


def mooring_bollard():
    iron = paint((44, 46, 50), 9111, chip=0.12, rust=0.3)
    return [Box((2.5, 0, 2.5), (13.5, 1.5, 13.5), iron), Box((5.5, 1.5, 5.5), (10.5, 9, 10.5), iron), Box((4.5, 9, 4.5), (11.5, 11, 11.5), iron),
            Box((1.5, 5.6, 7), (14.5, 7.4, 9), iron)]


def rope_coil():
    rope = M.decal(M.solid(ROPE, 0.1, seed=9121), lambda f, c: M.shade_where(c, (f.j % 2 == 0), 0.78))
    return [Box((2.5, 0, 2.5), (13.5, 2, 13.5), rope), Box((3.5, 2, 3.5), (12.5, 4, 12.5), rope), Box((4.5, 4, 4.5), (11.5, 5.6, 11.5), rope),
            Box((6.5, 5.6, 6.5), (9.5, 5.7, 9.5), M.solid((60, 50, 38), 0.05, seed=9122), skip=('down',)), Box((13.5, 0, 7), (16, 1.3, 8.6), rope)]


def wellhead():
    red = paint(RED, 9131, chip=0.3, rust=0.35)
    steel = metal(9132, rust=0.4)
    wheel = paint((40, 42, 46), 9133, chip=0.3, rust=0.3)
    return [Box((6, 0, 6), (10, 16, 10), red), Box((4.5, 0, 4.5), (11.5, 1.6, 11.5), steel), Box((4.5, 5, 4.5), (11.5, 6.6, 11.5), steel), Box((4.5, 12, 4.5), (11.5, 13.6, 11.5), steel),
            Box((10, 8, 6.8), (14.4, 10.6, 9.2), red), Box((1.6, 8, 6.8), (6, 10.6, 9.2), red),
            Box((14.4, 6.3, 5), (15.4, 12.3, 11), wheel), Box((0.6, 6.3, 5), (1.6, 12.3, 11), wheel)]


SINGLE = {
    'life_ring': (life_ring, 'wall', [(1, 1, 13.6, 15, 16, 16)]),
    'mooring_bollard': (mooring_bollard, 'solid', [(2.5, 0, 2.5, 13.5, 11, 13.5)]),
    'rope_coil': (rope_coil, 'loose', [(2.5, 0, 2.5, 13.5, 5.7, 13.5)]),
    'wellhead': (wellhead, 'solid', [(4.5, 0, 4.5, 11.5, 16, 11.5), (0.6, 6.3, 5, 15.4, 12.3, 11)]),
}
NAMES = {'life_ring': ('Life Ring', 'Can Simidi'), 'mooring_bollard': ('Mooring Bollard', 'Baba'), 'rope_coil': ('Coiled Rope', 'Halat Kangalı'),
         'wellhead': ('Wellhead Valve', 'Kuyu Başı Vanası')}
TAGS = ('carryon/tags/block/block_blacklist.json', 'carryon/tags/blocks/block_blacklist.json', 'tacz/tags/block/interact_key/whitelist.json')


def assets():
    for name, (fn, kind, shape) in SINGLE.items():
        D.MODELS[name] = (fn, 'cutout', 2)
        D.build_model(name)
        model = 'deadmeridian:block/' + name
        write(os.path.join(ASSETS, 'blockstates', name + '.json'), {'variants': D.horizontal_variants(model)})
        write(os.path.join(ASSETS, 'models/item', name + '.json'), {'parent': model, 'display': {'gui': D.gui_display(name)}})


def data():
    for name in SINGLE:
        write(os.path.join(DATA, 'deadmeridian/loot_table/blocks', name + '.json'), {'type': 'minecraft:block', 'pools': [{'rolls': 1, 'entries': [
            {'type': 'minecraft:item', 'name': 'deadmeridian:' + name}], 'conditions': [{'condition': 'minecraft:survives_explosion'}]}]})
    for tag in TAGS:
        path = os.path.join(DATA, tag)
        t = json.load(open(path))
        sample = next(v for v in t['values'] if isinstance(v, dict))
        for name in SINGLE:
            entry = dict(sample, id='deadmeridian:' + name)
            if entry not in t['values']:
                t['values'].append(entry)
        write(path, t)
    for lang, k in (('en_us', 0), ('tr_tr', 1)):
        path = os.path.join(ASSETS, 'lang', lang + '.json')
        d = json.load(open(path, encoding='utf-8'))
        for name in SINGLE:
            d['block.deadmeridian.' + name] = NAMES[name][k]
        json.dump(d, open(path, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)


def java():
    out = []
    for name, (fn, kind, shape) in SINGLE.items():
        boxes = ', '.join('new double[]{%s}' % ', '.join('%g' % v for v in b) for b in shape)
        if kind == 'wall':
            out.append('    public static final DeferredBlock<WallDecalBlock> %s = block("%s", p -> new WallDecalBlock(p, %s), decal(MapColor.COLOR_ORANGE, SoundType.WOOL));' % (name.upper(), name, boxes))
        else:
            solid = kind == 'solid'
            out.append('    public static final DeferredBlock<DecorBlock> %s = block("%s", p -> new DecorBlock(p, %s, %s), BlockBehaviour.Properties.of().mapColor(MapColor.%s)'
                       '.strength(%s).sound(SoundType.%s).noOcclusion()%s);' % (name.upper(), name, str(solid).lower(), boxes, 'METAL' if solid else 'SAND',
                                                                             '1.2F' if solid else '0.4F', 'METAL' if solid else 'WOOL', '' if solid else '.pushReaction(PushReaction.DESTROY)'))
    return '\n'.join(out)


if __name__ == '__main__':
    if sys.argv[1:] == ['java']:
        print(java())
    else:
        assets()
        data()
