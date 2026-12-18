import collections
import glob
import gzip
import json
import os
import random
import re
import struct
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = os.path.join(ROOT, 'tools/loot/out')
TRIALS = 3000
EMPTY_CONTAINER = 0.35
DROP_STACK = 0.35
KEPT = {'chests/classified', 'chests/boss_arena', 'chests/military_armory', 'chests/prison_armory', 'chests/nuclear_rare', 'containers/ammo_crate'}
SKILL_MAX = 0.05 + 0.07 + 0.08 + 0.10
CONTAINER_SHARED = {'kitchen_sink': 'kitchen_counter', 'newspaper_box': 'mailbox', 'military_jeep': 'military_vehicle', 'military_truck': 'military_vehicle',
                    'helicopter_wreck': 'military_vehicle', 'truck_cab': 'work_truck'}
VALUE = {'minecraft:iron_block': 9, 'minecraft:gold_block': 27, 'minecraft:diamond_block': 180, 'minecraft:emerald_block': 135, 'minecraft:netherite_block': 1800,
         'minecraft:raw_iron_block': 9, 'minecraft:raw_gold_block': 27, 'minecraft:lapis_block': 4.5, 'minecraft:redstone_block': 2.7, 'minecraft:copper_block': 2.7,
         'minecraft:coal_block': 1.8, 'minecraft:beacon': 300, 'minecraft:bell': 20, 'minecraft:light_weighted_pressure_plate': 6}


def nbt(path):
    data = gzip.open(path).read()
    pos = [0]

    def take(fmt, n):
        v = struct.unpack_from(fmt, data, pos[0])[0]
        pos[0] += n
        return v

    def text():
        n = take('>H', 2)
        v = data[pos[0]:pos[0] + n].decode('utf8', 'replace')
        pos[0] += n
        return v

    def payload(t):
        sizes = {1: ('>b', 1), 2: ('>h', 2), 3: ('>i', 4), 4: ('>q', 8), 5: ('>f', 4), 6: ('>d', 8)}
        if t in sizes:
            return take(*sizes[t])
        if t == 7:
            pos[0] += take('>i', 4)
            return None
        if t == 8:
            return text()
        if t == 9:
            et = take('>b', 1)
            return [payload(et) for _ in range(take('>i', 4))]
        if t == 10:
            out = {}
            while True:
                tt = take('>b', 1)
                if tt == 0:
                    return out
                key = text()
                out[key] = payload(tt)
        if t == 11:
            pos[0] += 4 * take('>i', 4)
            return None
        if t == 12:
            pos[0] += 8 * take('>i', 4)
            return None

    t = take('>b', 1)
    text()
    return payload(t)


def load_tables():
    tables = {}
    for base in ('res',):
        for f in glob.glob(os.path.join(ROOT, base, 'data/deadmeridian/loot_table/*/*.json')):
            rel = f.split('loot_table/')[1][:-5]
            if rel.startswith(('chests/', 'containers/')):
                tables[rel] = json.load(open(f))
    return tables


def count(spec, rng):
    if isinstance(spec, (int, float)):
        return int(spec)
    if spec.get('type', 'minecraft:uniform') in ('minecraft:uniform', 'uniform') or 'min' in spec:
        lo, hi = spec['min'], spec['max']
        return int(round(rng.uniform(lo, hi))) if isinstance(lo, float) or isinstance(hi, float) else rng.randint(int(lo), int(hi))
    return int(spec.get('value', 1))


def item_key(entry):
    name = entry['name']
    for fn in entry.get('functions', []):
        data = fn.get('components', {}).get('minecraft:custom_data', '')
        m = re.search(r'(GunId|AmmoId|AttachmentId):"([^"]+)"', data)
        if m:
            return name + '#' + m.group(2)
    return name


def roll(table, rng, tables, depth=0):
    out = []
    for pool in table.get('pools', []):
        if any(c.get('condition') == 'minecraft:random_chance' and rng.random() >= c['chance'] for c in pool.get('conditions', [])):
            continue
        for _ in range(count(pool['rolls'], rng)):
            entries = pool['entries']
            total = sum(e.get('weight', 1) for e in entries)
            r = rng.random() * total
            for e in entries:
                r -= e.get('weight', 1)
                if r < 0:
                    if e['type'] == 'minecraft:item':
                        n = 1
                        for fn in e.get('functions', []):
                            if fn['function'] == 'minecraft:set_count':
                                n = count(fn['count'], rng)
                        out.append([item_key(e), max(n, 0)])
                    elif e['type'] == 'minecraft:loot_table' and depth < 3:
                        ref = e.get('value', e.get('name', '')).split(':')[-1]
                        if ref in tables:
                            out += roll(tables[ref], rng, tables, depth + 1)
                    break
    return [o for o in out if o[1] > 0]


STACK_ONE = ('tacz:modern_kinetic_gun', 'tacz:attachment')


def scarce(rel, loot, rng):
    if rel in KEPT:
        return loot
    container = rel.startswith('containers/')
    if container and rng.random() < EMPTY_CONTAINER:
        return []
    kept = []
    for name, n in loot:
        if name in ('deadmeridian:keycard', 'deadmeridian:classified_file'):
            kept.append([name, n])
            continue
        if rng.random() < DROP_STACK:
            continue
        stackable = not (name.startswith(STACK_ONE) or CATEGORY.get(name.split('#')[0]) in ('equipment', 'weapon'))
        kept.append([name, max(1, (n + 1) // 2) if stackable and n > 1 else n])
    if not kept and loot and not container:
        name, _ = loot[rng.randrange(len(loot))]
        kept.append([name, 1])
    return kept


def extra(rel, loot, rng, chance):
    if not rel.startswith('chests/') or chance <= 0:
        return loot
    for i in range(len(loot)):
        if rng.random() < chance:
            loot[i][1] += max(1, loot[i][1] // 2)
    return loot


CATEGORY = {}


def categorize(name):
    n = name.split(':')[-1]
    if name.startswith('tacz:ammo') or n in ('aa_shell', 'hmg_belt'):
        return 'ammo'
    if name.startswith('tacz:modern_kinetic_gun') or n in ('molotov', 'pipe_bomb', 'grenade', 'smoke_grenade'):
        return 'weapon'
    if name.startswith('tacz:attachment'):
        return 'equipment'
    if n.startswith(('canned_', 'opened_')) or n in ('bread', 'potato', 'carrot', 'apple', 'cookie', 'beef', 'cooked_beef', 'porkchop', 'cooked_porkchop', 'chicken',
                                                     'cooked_chicken', 'mutton', 'baked_potato', 'melon_slice', 'sweet_berries', 'dried_kelp', 'pumpkin_pie',
                                                     'beetroot', 'wheat', 'wheat_seeds', 'sugar', 'egg', 'cooked_cod', 'cod', 'salmon', 'rabbit_stew', 'mushroom_stew'):
        return 'food'
    if n in ('golden_apple', 'enchanted_golden_apple'):
        return 'special'
    if n in ('energy_drink', 'honey_bottle', 'milk_bucket', 'potion', 'water_bucket'):
        return 'drink'
    if n in ('bandage', 'painkillers', 'first_aid_kit', 'antidote'):
        return 'medical'
    if n in ('iodine_pills', 'geiger_counter') or n.startswith('hazmat_'):
        return 'radiation'
    if n in ('keycard', 'classified_file', 'meridian_serum', 'engagement_ring') or n.startswith('dna_'):
        return 'story'
    if n in ('sulfuric_acid', 'aramid_polymer', 'kevlar_fiber', 'kevlar_fabric', 'ballistic_plate', 'iron_ingot', 'iron_nugget', 'gold_nugget', 'gold_ingot', 'copper_ingot',
             'leather', 'string', 'stick', 'gunpowder', 'redstone', 'coal', 'charcoal', 'slime_ball', 'glass_bottle', 'paper', 'feather', 'flint', 'bone', 'bone_meal',
             'rabbit_hide', 'chain', 'blaze_powder', 'quartz', 'lapis_lazuli', 'diamond', 'emerald', 'glowstone_dust', 'phantom_membrane'):
        return 'crafting'
    if n in ('torch', 'candle', 'compass', 'spyglass', 'book', 'flint_and_steel', 'shears', 'bowl', 'bucket', 'map', 'clock', 'lead', 'name_tag', 'writable_book',
             'can_opener', 'night_vision_goggles', 'camera_linker', 'rotten_flesh', 'wool', 'white_wool', 'oak_planks', 'ladder', 'campfire'):
        return 'utility'
    if n.endswith(('_helmet', '_chestplate', '_leggings', '_boots')) or n in ('backpack', 'shield', 'arrow', 'bow', 'crossbow'):
        return 'equipment'
    if n in ('fire_axe', 'police_baton', 'machete', 'katana', 'baseball_bat', 'spiked_bat', 'crowbar', 'sledgehammer', 'metal_pipe', 'hunting_knife', 'hammer',
             'cleaver', 'pipe_wrench') or n.endswith(('_sword', '_axe', '_pickaxe', '_shovel', '_hoe')):
        return 'weapon' if n in ('fire_axe', 'police_baton', 'machete', 'katana', 'baseball_bat', 'spiked_bat', 'crowbar', 'sledgehammer', 'metal_pipe',
                                 'hunting_knife', 'hammer', 'cleaver', 'pipe_wrench') or n.endswith('_sword') else 'equipment'
    if n.endswith('_spawn_egg'):
        return 'creative'
    return 'other'


RARITY = [(0.5, 'very_common'), (0.2, 'common'), (0.07, 'uncommon'), (0.02, 'rare'), (0.004, 'very_rare'), (0.0, 'exceptional')]


def rarity(p):
    for limit, name in RARITY:
        if p >= limit:
            return name
    return 'exceptional'


def simulate(tables):
    rng = random.Random(1205)
    stats = {}
    for rel, table in sorted(tables.items()):
        per = {}
        for bonus in (0.0, SKILL_MAX):
            items = collections.Counter()
            seen = collections.Counter()
            cats = collections.Counter()
            empty = 0
            for _ in range(TRIALS):
                loot = extra(rel, scarce(rel, roll(table, rng, tables), rng), rng, bonus)
                if not loot:
                    empty += 1
                for name in {n for n, _ in loot}:
                    seen[name] += 1
                for name, n in loot:
                    items[name] += n
                    cats[CATEGORY.setdefault(name.split('#')[0], categorize(name))] += n
            per[bonus] = {'empty': empty / TRIALS, 'items': {k: v / TRIALS for k, v in items.items()}, 'chance': {k: v / TRIALS for k, v in seen.items()},
                          'cats': {k: v / TRIALS for k, v in cats.items()}}
        stats[rel] = per
    return stats


def containers():
    blocks = set(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(ROOT, 'res/data/deadmeridian/loot_table/containers/*.json')))
    vehicles = set()
    for f in glob.glob(os.path.join(ROOT, 'res/assets/deadmeridian/blockstates/*.json')):
        n = os.path.basename(f)[:-5]
        if any(n.startswith(p) for p in ('sedan', 'suv', 'hatchback', 'offroad', 'taxi')):
            vehicles.add(n)
    result = {}
    for base in ('res',):
        for f in sorted(glob.glob(os.path.join(ROOT, base, 'data/deadmeridian/structure/**/*.nbt'), recursive=True)):
            rel = f.split('structure/')[1][:-4]
            d = nbt(f)
            palette = d.get('palette') or (d.get('palettes') or [[]])[0]
            tables = collections.Counter()
            value = collections.Counter()
            for b in d.get('blocks', []):
                state = palette[b['state']]
                name = state['Name']
                short = name.split(':')[1]
                props = state.get('Properties') or {}
                if props.get('part', '0') != '0' or props.get('half', 'lower') != 'lower':
                    continue
                tag = b.get('nbt') or {}
                if 'LootTable' in tag:
                    tables[tag['LootTable'].split(':')[-1]] += 1
                elif name.startswith('deadmeridian:') and (short in blocks or short in CONTAINER_SHARED or short in vehicles):
                    tables['containers/' + CONTAINER_SHARED.get(short, 'car' if short in vehicles else short)] += 1
                elif name in ('minecraft:chest', 'minecraft:barrel', 'minecraft:trapped_chest') and 'Items' in tag and tag['Items']:
                    tables['<fixed items>'] += 1
                if name in VALUE:
                    value[name] += 1
            result[rel] = {'tables': tables, 'value': value, 'iron': sum(VALUE[k] * v for k, v in value.items())}
    return result


def family(rel):
    head = rel.split('/')[0]
    return head if '/' in rel else rel


def registry():
    lang = json.load(open(os.path.join(ROOT, 'res/assets/deadmeridian/lang/en_us.json')))
    java = ''
    for f in glob.glob(os.path.join(ROOT, 'src/**/*.java'), recursive=True):
        java += open(f, encoding='utf8').read()
    recipes = collections.defaultdict(list)
    uses = collections.defaultdict(list)
    for f in glob.glob(os.path.join(ROOT, '*/data/deadmeridian/recipe/*.json')) + glob.glob(os.path.join(ROOT, 'res/data/deadmeridian/recipe/*.json')) + glob.glob(
            os.path.join(ROOT, 'res/data/deadmeridian/recipe/*.json')):
        text = open(f).read()
        name = os.path.basename(f)[:-5]
        try:
            r = json.loads(text)
        except ValueError:
            continue
        result = r.get('result', {})
        out = result.get('id') if isinstance(result, dict) else result
        if out:
            recipes[out].append(name)
        for m in set(re.findall(r'"(deadmeridian:[a-z0-9_]+)"', text)) - {out}:
            uses[m].append(name)
    return lang, java, recipes, uses


def main():
    os.makedirs(OUT, exist_ok=True)
    tables = load_tables()
    stats = simulate(tables)
    cont = containers()
    lang, java, recipes, uses = registry()
    in_loot = collections.defaultdict(list)
    for rel, per in stats.items():
        for name, p in per[0.0]['chance'].items():
            in_loot[name.split('#')[0]].append((rel, p))
    write_registry(lang, java, recipes, uses, in_loot)
    write_report(tables, stats, cont)


def write_registry(lang, java, recipes, uses, in_loot):
    rows = []
    for key in sorted(lang):
        parts = key.split('.')
        if len(parts) != 3 or parts[0] not in ('item', 'block') or parts[1] != 'deadmeridian':
            continue
        n = parts[2]
        rid = 'deadmeridian:' + n
        literal = f'"{n}"' in java
        model = os.path.exists(os.path.join(ROOT, f'res/assets/deadmeridian/models/item/{n}.json'))
        state = 'kayıtlı (kaynakta)' if literal else ('kayıtlı (dolaylı kayıt)' if model else 'yalnızca çeviri')
        cat = categorize(rid) if parts[0] == 'item' else 'decor'
        source = ', '.join(f'{t} {p:.0%}' for t, p in sorted(in_loot.get(rid, []), key=lambda x: -x[1])[:3])
        rows.append(f"| {lang[key]} | `{rid}` | {'öğe' if parts[0] == 'item' else 'blok'} | {cat} | {state} | {', '.join(recipes.get(rid, [])[:2]) or '-'} | "
                    f"{len(uses.get(rid, []))} | {source or '-'} |")
    head = ['# Dead Meridian – Eşya Kaydı', '',
            'Otomatik üretilir: `python3 tools/loot/analyze.py .` (dil dosyası + Java kaynağı + tarifler + loot tabloları). Elle düzenleme yerine betiği güncelle.',
            'Durum: **kaynakta** = registry adı Java\'da birebir geçiyor; **dolaylı kayıt** = döngüyle kaydediliyor (kıyafet seti, blok öğesi) ve öğe modeli var; '
            '**yalnızca çeviri** = kayıt kanıtı yok. Arsenal eklentileri (planlı) bu listede yok. Mod sütunu: hepsi ana mod (`deadmeridian`); Buildings öğe kaydetmez.',
            'Kategori önerilen loot kategorisidir (`tools/loot/analyze.py::categorize`). Kaynak = loot tablosu ve konteyner başına görünme olasılığı (ScarceLoot sonrası, bonussuz).',
            '', '| Ad | Registry ID | Tür | Kategori | Durum | Tarif (çıktı) | Tarifte kullanım | En sık loot kaynağı |', '|---|---|---|---|---|---|---|---|']
    open(os.path.join(ROOT, 'ITEM_REGISTRY.md'), 'w').write('\n'.join(head + rows) + '\n')


def write_report(tables, stats, cont):
    L = ['# Loot analizi (simülasyon, aday düzeyi)', '',
         f'Her tablo {TRIALS} kez gerçek tablo mantığıyla (pool, ağırlık, random_chance, set_count, ScarceLoot, ExtraLoot) simüle edildi. Oyun içi test değildir.', '',
         '## Tablo başına (bonussuz / %30 yetenek bonusu)', '', '| Tablo | Boş | Ort. eşya | Kategoriler (bonussuz) | Ort. eşya %30 bonus |', '|---|---|---|---|---|']
    for rel, per in stats.items():
        a, b = per[0.0], per[SKILL_MAX]
        cats = ', '.join(f'{k} {v:.1f}' for k, v in sorted(a['cats'].items(), key=lambda x: -x[1]))
        L.append(f"| {rel} | {a['empty']:.0%} | {sum(a['items'].values()):.1f} | {cats} | {sum(b['items'].values()):.1f} |")
    L += ['', '## Yapı başına (NBT konteyner sayımı × tablo beklentisi)', '',
          'Çok parçalı jigsaw yapılarda (hospital, research, nuclear, scrapyard, waste_depot, city) her parça dosyası ayrı satırdır; gerçek yapı birkaç parçadan oluşur.', '',
          '| Yapı/parça | Konteynerler | Ort. eşya | Tamamen boş olasılığı | Kategoriler | Değerli blok (demir eşdeğeri) |', '|---|---|---|---|---|---|']
    fam = collections.defaultdict(lambda: [0, 0.0, 1.0, collections.Counter(), 0.0])
    for rel, c in cont.items():
        total = 0.0
        empty = 1.0
        cats = collections.Counter()
        unknown = []
        for t, n in c['tables'].items():
            if t not in stats:
                unknown.append(t)
                continue
            s = stats[t][0.0]
            total += n * sum(s['items'].values())
            empty *= s['empty'] ** n
            for k, v in s['cats'].items():
                cats[k] += n * v
        if not c['tables'] and not c['iron']:
            continue
        cats_s = ', '.join(f'{k} {v:.1f}' for k, v in cats.most_common(4))
        L.append(f"| {rel} | {sum(c['tables'].values())}{' (+' + ','.join(unknown) + ')' if unknown else ''} | {total:.1f} | {empty:.0%} | {cats_s} | {c['iron']:.0f} |")
        f = fam[family(rel)]
        f[0] += sum(c['tables'].values())
        f[1] += total
        f[4] += c['iron']
    L += ['', '## Değerli blok kullanımı (yapıların sökülmesi)', '', 'Yalnızca vanilla tariflerle tekrar malzemeye çevrilebilen bloklar sayılır (demir eşdeğeri; altın 3, elmas 20 demir). Demir parmaklık, örs, huni, kazan, ray, zincir vanilla\'da geri çevrilemez; Create gibi modlarla geri dönüşüm ayrıca doğrulanmalıdır.', '', '| Dosya | Blok: adet | Demir eşdeğeri |', '|---|---|---|']
    for rel, c in sorted(cont.items(), key=lambda x: -x[1]['iron']):
        if c['iron'] >= 9:
            L.append(f"| {rel} | {', '.join(f'{k.split(':')[1]}: {v}' for k, v in c['value'].most_common(5))} | {c['iron']:.0f} |")
    rare = collections.defaultdict(float)
    for rel, per in stats.items():
        for k, v in per[0.0]['chance'].items():
            rare[k] = max(rare[k], v)
    L += ['', '## Eşya nadirliği (herhangi bir tabloda konteyner başına en yüksek görünme olasılığı)', '', '| Eşya | En yüksek olasılık | Önerilen nadirlik |', '|---|---|---|']
    for k, v in sorted(rare.items(), key=lambda x: -x[1]):
        L.append(f'| {k} | {v:.1%} | {rarity(v)} |')
    open(os.path.join(OUT, 'report.md'), 'w').write('\n'.join(L) + '\n')
    json.dump({rel: per[0.0] for rel, per in stats.items()}, open(os.path.join(OUT, 'tables.json'), 'w'), indent=1)
    print('\n'.join(L[:60]))


main()
