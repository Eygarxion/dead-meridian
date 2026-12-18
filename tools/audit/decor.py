import collections
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'structures'))
import decor
import reconnect


def main():
    only = sys.argv[1:]
    by_kind = collections.Counter()
    rows = []
    for path in reconnect.paths():
        if only and not any(a in path for a in only):
            continue
        root, states, blocks, index = reconnect.read(path)
        found = decor.problems(blocks)
        if not found:
            continue
        local = collections.Counter((name, what) for _, name, what, _, _ in found)
        by_kind.update(local)
        rows.append((len(found), os.path.relpath(path, reconnect.ROOT), local.most_common(4), found[0]))
    rows.sort(reverse=True)
    print('total', sum(by_kind.values()), 'files', len(rows))
    for key, n in by_kind.most_common(40):
        print('  ', n, key)
    for n, name, top, sample in rows[:25]:
        print(n, name, top, sample)


if __name__ == '__main__':
    main()
