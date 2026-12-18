import collections
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'gear'))
import nbt
import shapes

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
SOURCES = [os.path.join(ROOT, 'res', 'data', 'deadmeridian', 'structure')]
PROTECTED = ('prison',)


def paths():
    for source in SOURCES:
        for path in sorted(glob.glob(os.path.join(source, '**', '*.nbt'), recursive=True)):
            yield path


def protected(path):
    return os.path.splitext(os.path.basename(path))[0] in PROTECTED


def read(path):
    root = nbt.load_raw(path)
    palette = root['palette'].value
    states = []
    for entry in palette:
        name = nbt.plain(entry['Name'])
        props = {k: nbt.plain(v) for k, v in entry['Properties'].value.items()} if 'Properties' in entry else {}
        states.append((name[10:] if name.startswith('minecraft:') else name, props))
    blocks = {}
    index = {}
    for i, block in enumerate(root['blocks'].value):
        pos = tuple(block['pos'].value)
        blocks[pos] = states[nbt.plain(block['state'])]
        index[pos] = i
    return root, states, blocks, index


def write(path, root, states, blocks, index, before):
    palette = root['palette'].value
    lookup = {(name, tuple(sorted(props.items()))): i for i, (name, props) in enumerate(states)}
    for pos, block in blocks.items():
        if block == before[pos]:
            continue
        key = (block[0], tuple(sorted(block[1].items())))
        if key not in lookup:
            lookup[key] = len(palette)
            name = block[0] if ':' in block[0] else 'minecraft:' + block[0]
            entry = {'Name': nbt.Tag(nbt.STRING, name)}
            if block[1]:
                entry['Properties'] = nbt.Tag(nbt.COMPOUND, {k: nbt.Tag(nbt.STRING, v) for k, v in sorted(block[1].items())})
            palette.append(entry)
        root['blocks'].value[index[pos]]['state'] = nbt.Tag(nbt.INT, lookup[key])
    nbt.save(path, root)


def main():
    apply = '--apply' in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith('--')]
    pairs = collections.Counter()
    touched = 0
    left = 0
    for path in paths():
        if only and not any(a in path for a in only):
            continue
        root, states, blocks, index = read(path)
        issues = shapes.audit(blocks)
        if protected(path):
            if issues:
                print('protected, %d left as is: %s' % (len(issues), os.path.relpath(path, ROOT)))
            continue
        before = dict(blocks)
        changed = shapes.resolve(blocks)
        for _, kind, _, what, other in issues:
            pairs[(kind, what, other)] += 1
        remaining = shapes.audit(blocks)
        left += len(remaining)
        if changed:
            touched += 1
            print('%4d changed, %d issues before, %d after: %s' % (changed, len(issues), len(remaining), os.path.relpath(path, ROOT)))
            if apply:
                write(path, root, states, blocks, index, before)
    print('files changed', touched, 'applied' if apply else 'dry run', 'remaining issues', left)
    for key, n in pairs.most_common(20):
        print('  ', n, key)


if __name__ == '__main__':
    main()
