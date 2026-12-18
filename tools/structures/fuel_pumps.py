import sys

sys.path.insert(0, 'tools')
import nbt
from nbt import COMPOUND, INT, STRING, Tag

CITY = 'res/data/deadmeridian/structure/city/outer/gas_station.nbt'
STATIONS = ['res/data/deadmeridian/structure/gas_station.nbt',
            'res/data/deadmeridian/structure/gas_station_1.nbt',
            'res/data/deadmeridian/structure/gas_station_2.nbt']


def state(root, name, props=None):
    palette = root['palette'].value
    for i, entry in enumerate(palette):
        have = nbt.plain(entry)
        if have['Name'] == name and (have.get('Properties') or None) == (props or None):
            return i
    entry = {'Name': Tag(STRING, name)}
    if props:
        entry['Properties'] = Tag(COMPOUND, {k: Tag(STRING, v) for k, v in props.items()})
    palette.append(entry)
    return len(palette) - 1


def blocks(root):
    return {tuple(nbt.plain(b['pos'])): b for b in root['blocks'].value}


def put(at, pos, index):
    at[pos]['state'] = Tag(INT, index)
    at[pos].pop('nbt', None)


def name_at(root, at, pos):
    return nbt.plain(root['palette'].value[nbt.plain(at[pos]['state'])])['Name'] if pos in at else None


def city():
    root = nbt.load_raw(CITY)
    at = blocks(root)
    air = state(root, 'minecraft:air')
    done = 0
    for x, facing in ((23, 'west'), (24, 'east'), (27, 'west'), (28, 'east')):
        for z in (15, 20):
            column = [name_at(root, at, (x, y, z)) for y in range(1, 5)]
            assert column == ['minecraft:gray_concrete', 'minecraft:white_concrete', 'minecraft:black_stained_glass', 'minecraft:red_concrete'], column
            put(at, (x, 1, z), state(root, 'deadmeridian:fuel_pump', {'facing': facing, 'half': 'lower'}))
            put(at, (x, 2, z), state(root, 'deadmeridian:fuel_pump', {'facing': facing, 'half': 'upper'}))
            put(at, (x, 3, z), air)
            put(at, (x, 4, z), air)
            done += 1
    nbt.save(CITY, root)
    return done


def station(path):
    root = nbt.load_raw(path)
    at = blocks(root)
    air = state(root, 'minecraft:air')
    done = 0
    for pos in list(at):
        props = nbt.plain(root['palette'].value[nbt.plain(at[pos]['state'])])
        if props['Name'].startswith('deadmeridian:fuel_pump') and props.get('Properties', {}).get('half') == 'upper':
            x, y, z = pos
            above = (x, y + 2, z)
            if name_at(root, at, above) == 'minecraft:red_concrete' and name_at(root, at, (x, y + 1, z)) == 'minecraft:air':
                put(at, above, air)
                done += 1
    nbt.save(path, root)
    return done


print('city pumps', city())
for path in STATIONS:
    print(path, 'caps removed', station(path))
