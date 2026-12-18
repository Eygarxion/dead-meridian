import glob
import json
import os
import re
import tomllib

MODS = {'deadmeridian': 'res', 'deadmeridian_modpack': 'modpack/res'}
SRC = {'deadmeridian': 'src', 'deadmeridian_modpack': 'modpack/src'}
problems = []
known = set()
for mod, root in MODS.items():
    for path in glob.glob(root + '/**/*.json', recursive=True) + glob.glob(root + '/**/*.mcmeta', recursive=True):
        try:
            json.load(open(path, encoding='utf-8'))
        except Exception as error:
            problems.append('bad json %s: %s' % (path, error))
    try:
        tomllib.load(open(root + '/META-INF/neoforge.mods.toml', 'rb'))
    except Exception as error:
        problems.append('bad toml %s: %s' % (root, error))
    lang = root + '/assets/%s/lang/' % mod
    tr = json.load(open(lang + 'tr_tr.json', encoding='utf-8')) if os.path.exists(lang + 'tr_tr.json') else {}
    en = json.load(open(lang + 'en_us.json', encoding='utf-8')) if os.path.exists(lang + 'en_us.json') else {}
    for key in sorted(set(tr) ^ set(en)):
        problems.append('lang only in %s: %s %s' % ('tr' if key in tr else 'en', mod, key))
    for key in en:
        m = re.match(r'(item|block)\.%s\.([a-z0-9_]+)$' % mod, key)
        if m:
            known.add(mod + ':' + m.group(2))
    java = ''.join(open(p, encoding='utf-8').read() for p in glob.glob(SRC[mod] + '/**/*.java', recursive=True))
    for name in re.findall(r'register\w*\("([a-z0-9_]+)"', java):
        known.add(mod + ':' + name)
    for key in re.findall(r'translatable\("([a-z_]+\.%s\.[a-z0-9_.]+)"' % mod, java):
        if key not in tr and not key.endswith('.'):
            problems.append('lang key used in code but missing: ' + key)
    sounds = root + '/assets/%s/sounds.json' % mod
    if os.path.exists(sounds):
        used = set()
        for event, body in json.load(open(sounds)).items():
            for entry in body.get('sounds', []):
                name = entry if isinstance(entry, str) else entry['name']
                used.add(name)
                ns, path = name.split(':') if ':' in name else ('minecraft', name)
                if ns in MODS and not os.path.exists('%s/assets/%s/sounds/%s.ogg' % (MODS[ns], ns, path)):
                    problems.append('sound file missing: %s (%s)' % (name, event))
            if body.get('subtitle') and body['subtitle'].split('.')[1] == mod and body['subtitle'] not in tr:
                problems.append('subtitle missing: ' + body['subtitle'])
    for path in glob.glob(root + '/assets/%s/models/item/*.json' % mod):
        model = json.load(open(path))
        for tex in (model.get('textures') or {}).values():
            ns, name = tex.split(':') if ':' in tex else ('minecraft', tex)
            if ns in MODS and not os.path.exists('%s/assets/%s/textures/%s.png' % (MODS[ns], ns, name)):
                problems.append('texture missing: %s in %s' % (tex, path))
    for path in glob.glob(root + '/*.mixins.json'):
        config = json.load(open(path))
        for name in config.get('mixins', []) + config.get('client', []) + config.get('server', []):
            if not os.path.exists(SRC[mod] + '/' + config['package'].replace('.', '/') + '/' + name.replace('.', '/') + '.java'):
                problems.append('mixin class missing: %s %s' % (path, name))


def ids(node, out):
    if isinstance(node, dict):
        for key, value in node.items():
            if key in ('item', 'id', 'name') and isinstance(value, str) and value.split(':')[0] in MODS:
                out.add(value)
            else:
                ids(value, out)
    elif isinstance(node, list):
        for value in node:
            ids(value, out)


for mod, root in MODS.items():
    for kind in ('recipe', 'loot_table'):
        for path in glob.glob(root + '/data/*/%s/**/*.json' % kind, recursive=True):
            found = set()
            ids(json.load(open(path)), found)
            for name in sorted(found):
                if name not in known and not name.split(':')[1].startswith(('containers/', 'chests/', 'blocks/', 'entities/', 'gameplay/')):
                    problems.append('unknown id %s in %s' % (name, path))
print('\n'.join(problems) if problems else 'clean')
print(len(problems), 'problems')
