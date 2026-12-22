import glob
import json
import os
import re

A = 'res/assets/deadmeridian/'
D = 'res/data/deadmeridian/'
reg = open('src/com/eygarxion/deadmeridian/registry/ModItems.java').read() + open('src/com/eygarxion/deadmeridian/registry/ModWeapons.java').read()
blocks_src = open('src/com/eygarxion/deadmeridian/registry/ModBlocks.java').read()
items = set(re.findall(r'ITEMS\.register\("([a-z0-9_]+)"', reg))
items |= {n + '_spawn_egg' for n in re.findall(r'egg\("([a-z0-9_]+)"', reg)}
items |= set(re.findall(r'(?:blunt|blade)\("([a-z0-9_]+)"', reg))
for name in re.findall(r'outfit\("([a-z_]+)"', open('src/com/eygarxion/deadmeridian/registry/ModArmor.java').read()):
    items |= {name + '_' + t for t in ('helmet', 'chestplate', 'leggings', 'boots')}
blocks = set(re.findall(r'(?:block|container)\("([a-z0-9_]+)"', blocks_src))
blocks.discard('main')
en = json.load(open(A + 'lang/en_us.json'))
tr = json.load(open(A + 'lang/tr_tr.json'))
probs = []
for n in sorted(items):
    if not os.path.exists(A + 'models/item/%s.json' % n) and not os.path.exists(A + 'items/%s.json' % n):
        probs.append('item model: ' + n)
    if 'item.deadmeridian.' + n not in en:
        probs.append('item lang en: ' + n)
    if 'item.deadmeridian.' + n not in tr:
        probs.append('item lang tr: ' + n)
for n in sorted(blocks):
    if not os.path.exists(A + 'blockstates/%s.json' % n):
        probs.append('blockstate: ' + n)
    if not os.path.exists(A + 'models/item/%s.json' % n):
        probs.append('block item model: ' + n)
    if 'block.deadmeridian.' + n not in en or 'block.deadmeridian.' + n not in tr:
        probs.append('block lang: ' + n)
    if not os.path.exists(D + 'loot_table/blocks/%s.json' % n):
        probs.append('loot: ' + n)
snd = json.load(open(A + 'sounds.json'))
for ev, d in snd.items():
    for s in d.get('sounds', []):
        nm = s['name'] if isinstance(s, dict) else s
        if isinstance(s, dict) and s.get('type') == 'event':
            continue
        ns, path = nm.split(':')
        if ns == 'deadmeridian' and not os.path.exists(A + 'sounds/' + path + '.ogg'):
            probs.append('sound file: %s (%s)' % (path, ev))
    sub = d.get('subtitle')
    if sub and (sub not in en or sub not in tr):
        probs.append('subtitle lang: ' + sub)
for f in glob.glob(D + 'recipe/**/*.json', recursive=True):
    r = json.load(open(f))
    ids = [r.get('result', {}).get('id', '')]
    ids += [v.get('item', '') for v in r.get('key', {}).values() if isinstance(v, dict)]
    ids += [i.get('item', '') for i in r.get('ingredients', []) if isinstance(i, dict)]
    for i in ids:
        if i.startswith('deadmeridian:') and i.split(':')[1] not in items | blocks:
            probs.append('recipe ref %s in %s' % (i, f))
for f in glob.glob(D + 'loot_table/**/*.json', recursive=True):
    for i in re.findall(r'"name": "deadmeridian:([a-z0-9_]+)"', open(f).read()):
        if i not in items | blocks:
            probs.append('loot ref %s in %s' % (i, f))
print(len(items), 'items', len(blocks), 'blocks')
print('\n'.join(probs) if probs else 'OK')
