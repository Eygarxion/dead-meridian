import json
import math
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(__file__))
from bandit_chunks import chunks, d

ROOT = os.path.join(os.path.dirname(__file__), '..', 'res')
SOUNDS = os.path.join(ROOT, 'assets', 'deadmeridian', 'sounds', 'bandit')
TAG = re.compile(r'\[[^\]]*\]\s*')


def encode(data, path):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '-', '-ac', '1', '-c:a', 'libvorbis', '-q:a', '6', path], input=data, check=True)


def keys():
    c = chunks()
    return [k for k, _ in c['combat'] + c['talk']] + ['pain0', 'pain1', 'pain2']


def stamp(name):
    m = re.search(r'ElevenLabs_(\d{4}-\d\d-\d\dT\d\d_\d\d_\d\d)_', name)
    return m.group(1) if m else None


def assign(folder, lang, voice, prefix, since):
    files = sorted(f for f in os.listdir(folder) if f.startswith('ElevenLabs_') and prefix in f and stamp(f) >= since)
    want = keys()
    if len(files) != len(want):
        raise SystemExit('%s v%d: %d files for %d lines' % (lang, voice, len(files), len(want)))
    out = os.path.join(SOUNDS, lang, 'v%d' % voice)
    os.makedirs(out, exist_ok=True)
    for key, f in zip(want, files):
        with open(os.path.join(folder, f), 'rb') as mp3:
            encode(mp3.read(), os.path.join(out, key + '.ogg'))


def unbundle(mp3, index, lang, voice):
    data = open(mp3, 'rb').read()
    entries = json.load(open(index))
    want = keys()
    if len(entries) != len(want) or sum(e['size'] for e in entries) != len(data):
        raise SystemExit('bundle mismatch: %d entries, %d bytes vs %d' % (len(entries), len(data), sum(e['size'] for e in entries)))
    out = os.path.join(SOUNDS, lang, 'v%d' % voice)
    os.makedirs(out, exist_ok=True)
    pos = 0
    for key, e in zip(want, entries):
        encode(data[pos:pos + e['size']], os.path.join(out, key + '.ogg'))
        pos += e['size']


def duration(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True)
    return float(r.stdout.strip())


def build():
    durations = {}
    subtitles = {'tr': {}, 'en': {}}
    text = {}
    c = chunks()
    for k, pair in c['combat'] + c['talk']:
        text[k] = pair
    for lang in ('tr', 'en'):
        base = os.path.join(SOUNDS, lang)
        if not os.path.isdir(base):
            continue
        for vdir in sorted(os.listdir(base)):
            for f in sorted(os.listdir(os.path.join(base, vdir))):
                key = f[:-4]
                ticks = math.ceil(duration(os.path.join(base, vdir, f)) * 20)
                durations[key] = max(durations.get(key, 0), ticks)
    for key, (tr, en) in text.items():
        subtitles['tr']['subtitles.deadmeridian.bandit.' + key] = TAG.sub('', tr)
        subtitles['en']['subtitles.deadmeridian.bandit.' + key] = TAG.sub('', en)
    role = lambda r: ord(r) - ord('A')
    dialogue = {
        'duration': durations,
        'mumble': ['mumble%d' % i for i in range(len(d['mumble']))],
        'combat': {cat: [[[role(r), '%s%d_%d' % (cat, si, li)] for li, (r, _, _) in enumerate(sc)] for si, sc in enumerate(scenes)] for cat, scenes in d['combat'].items()},
        'talk': [[[role(r), 'talk%d_%d' % (si, li)] for li, (r, _, _) in enumerate(sc)] for si, sc in enumerate(d['talk'])],
    }
    os.makedirs(os.path.join(ROOT, 'data', 'deadmeridian', 'bandit'), exist_ok=True)
    json.dump(dialogue, open(os.path.join(ROOT, 'data', 'deadmeridian', 'bandit', 'dialogue.json'), 'w'), indent=1)
    for lang, code in (('tr', 'tr_tr'), ('en', 'en_us')):
        path = os.path.join(ROOT, 'assets', 'deadmeridian', 'lang', code + '.json')
        table = json.load(open(path))
        table.update(subtitles[lang])
        json.dump(table, open(path, 'w'), ensure_ascii=False, indent=2)
    print('lines', len(durations))


if __name__ == '__main__':
    if sys.argv[1] == 'bundle':
        unbundle(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]))
    elif sys.argv[1] == 'assign':
        assign(sys.argv[2], sys.argv[3], int(sys.argv[4]), sys.argv[5], sys.argv[6])
    else:
        build()
