import os
import re
import shutil
import sys

SRC = 'quests/ftbquests/quests'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'res/deadmeridian_quests'
CHAPTERS = ['first_days', 'story', 'arsenal', 'world', 'base', 'radiation']
BASE_NAMESPACES = {'deadmeridian', 'minecraft'}
RENAME = {'arsenal': 'weapons'}

TEXT_FIXES = {
    'en_us': [
        ('\t\t"- You get thirsty, and your body temperature matters. Dirty water makes you sick, winter freezes you. See the Water and Climate chapter."\n', ''),
        ('Kill 100 zombies. Every kill earns experience in the skill tree.', 'Kill 100 zombies. With Pufferfish\'s Skills installed, every kill earns skill tree experience.'),
    ],
    'tr_tr': [
        ('\t\t"- Susuzluk ve vücut sıcaklığın var. Kirli su hasta eder, kışın donarsın. Ayrıntılar Su ve İklim bölümünde."\n', ''),
        ('100 zombi öldür. Her öldürme yetenek ağacında tecrübe kazandırır.', '100 zombi öldür. Pufferfish\'s Skills kuruluysa her öldürme yetenek ağacında tecrübe kazandırır.'),
    ],
}
FLAGS = re.compile(r'thirst|temperat|climate|season|kitchen|create\b|farmer|backpack|sleeping bag|coffee|ration|gun smith|susuz|sıcaklık|iklim|mevsim|mutfak|sırt çanta|uyku tulumu|kahve|silah tezgâhı|silah tezgahı', re.I)


class Raw(str):
    pass


def parse(text):
    pos = 0

    def skip():
        nonlocal pos
        while pos < len(text) and text[pos] in ' \t\r\n,':
            pos += 1

    def string():
        nonlocal pos
        pos += 1
        out = []
        while text[pos] != '"':
            if text[pos] == '\\':
                out.append(text[pos:pos + 2])
                pos += 2
            else:
                out.append(text[pos])
                pos += 1
        pos += 1
        return '"' + ''.join(out) + '"'

    def value():
        nonlocal pos
        skip()
        c = text[pos]
        if c == '{':
            pos += 1
            obj = {}
            while True:
                skip()
                if text[pos] == '}':
                    pos += 1
                    return obj
                if text[pos] == '"':
                    key = string()
                else:
                    start = pos
                    while text[pos] not in ':':
                        pos += 1
                    key = text[start:pos].strip()
                skip()
                pos += 1
                obj[key] = value()
        if c == '[':
            pos += 1
            items = []
            while True:
                skip()
                if text[pos] == ']':
                    pos += 1
                    return items
                items.append(value())
        if c == '"':
            return Raw(string())
        start = pos
        while text[pos] not in ' \t\r\n,]}':
            pos += 1
        return Raw(text[start:pos])

    return value()


def dump(v, depth=0):
    tab = '\t'
    if isinstance(v, dict):
        if not v:
            return '{ }'
        inner = ''.join(f'{tab * (depth + 1)}{k}: {dump(x, depth + 1)}\n' for k, x in v.items())
        return '{\n' + inner + tab * depth + '}'
    if isinstance(v, list):
        if not v:
            return '[ ]'
        inner = ''.join(f'{tab * (depth + 1)}{dump(x, depth + 1)}\n' for x in v)
        return '[\n' + inner + tab * depth + ']'
    return str(v)


def namespaces(node, found):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == 'id' and isinstance(v, Raw) and v.startswith('"') and ':' in v:
                found.add(v.strip('"').split(':')[0])
            namespaces(v, found)
    elif isinstance(node, list):
        for v in node:
            namespaces(v, found)
    return found


def unq(v):
    return v.strip('"')


def build(variant_mods):
    allowed = BASE_NAMESPACES | set(variant_mods)
    kept_ids = set()
    chapters = {}
    for name in CHAPTERS:
        chapter = parse(open(os.path.join(SRC, 'chapters', name + '.snbt'), encoding='utf-8').read())
        quests = chapter['quests']
        removed = {}
        keep = []
        for q in quests:
            if namespaces(q, set()) - allowed:
                removed[unq(q['id'])] = [unq(d) for d in q.get('dependencies', [])]
            else:
                keep.append(q)

        def resolve(dep, seen=()):
            if dep not in removed:
                return [dep]
            out = []
            for d in removed[dep]:
                if d not in seen:
                    out += resolve(d, seen + (dep,))
            return out

        for q in keep:
            if 'dependencies' in q:
                deps = []
                for d in q['dependencies']:
                    for r in resolve(unq(d)):
                        if r not in deps:
                            deps.append(r)
                q['dependencies'] = [Raw('"' + d + '"') for d in deps]
                if not deps:
                    del q['dependencies']
        chapter['quests'] = keep
        if 'quest_links' in chapter:
            chapter['quest_links'] = [link for link in chapter['quest_links'] if unq(link.get('linked_quest', '""')) not in removed]
        for q in keep:
            kept_ids.add(unq(q['id']))
            for t in q.get('tasks', []):
                kept_ids.add(unq(t['id']))
            for r in q.get('rewards', []):
                kept_ids.add(unq(r['id']))
        kept_ids.add(unq(chapter['id']))
        chapters[name] = chapter
    return chapters, kept_ids


def write(target, chapters, kept_ids):
    if os.path.exists(target):
        shutil.rmtree(target)
    os.makedirs(os.path.join(target, 'chapters'))
    os.makedirs(os.path.join(target, 'lang'))
    shutil.copy(os.path.join(SRC, 'data.snbt'), os.path.join(target, 'data.snbt'))
    for name, chapter in chapters.items():
        name = RENAME.get(name, name)
        chapter['filename'] = Raw('"' + name + '"')
        open(os.path.join(target, 'chapters', name + '.snbt'), 'w', encoding='utf-8').write(dump(chapter) + '\n')
    for lang in ('en_us', 'tr_tr'):
        text = open(os.path.join(SRC, 'lang', lang + '.snbt'), encoding='utf-8').read()
        for old, new in TEXT_FIXES[lang]:
            if old not in text:
                sys.exit(f'text fix not found in {lang}: {old[:60]}')
            text = text.replace(old, new)
        entries = parse(text)
        kept = {}
        for key, value in entries.items():
            parts = unq(key).split('.')
            if len(parts) >= 2 and (parts[0] == 'file' or parts[1] in kept_ids):
                kept[key] = value
        out = dump(kept)
        for line in out.split('\n'):
            if FLAGS.search(line):
                print(f'review {lang}: {line.strip()[:120]}')
        open(os.path.join(target, 'lang', lang + '.snbt'), 'w', encoding='utf-8').write(out + '\n')


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    for variant, mods in (('plain', []), ('tacz', ['tacz'])):
        chapters, kept = build(mods)
        write(os.path.join(OUT, variant), chapters, kept)
        print(variant, {n: len(c['quests']) for n, c in chapters.items()})


main()
