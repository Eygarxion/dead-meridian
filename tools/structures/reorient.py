import collections
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import decor
import reconnect


def main():
    apply = '--apply' in sys.argv
    only = [a for a in sys.argv[1:] if not a.startswith('--')]
    total = collections.Counter()
    for path in reconnect.paths():
        if only and not any(a in path for a in only):
            continue
        if reconnect.protected(path):
            continue
        root, states, blocks, index = reconnect.read(path)
        before = dict(blocks)
        found = decor.problems(blocks)
        turned = decor.orient(blocks)
        if not turned:
            continue
        left = decor.problems(blocks)
        for pos in blocks:
            if blocks[pos] != before[pos]:
                total[(decor.mod_short(blocks[pos][0]), before[pos][1].get('facing'), blocks[pos][1].get('facing'))] += 1
        print('%4d turned, %d problems before, %d after: %s' % (turned, len(found), len(left), os.path.relpath(path, reconnect.ROOT)))
        if apply:
            reconnect.write(path, root, states, blocks, index, before)
    print('applied' if apply else 'dry run')
    for key, n in total.most_common(15):
        print('  ', n, key)


if __name__ == '__main__':
    main()
