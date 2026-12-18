import json, sys
d = json.load(open('tools/bandit_lines.json'))

def chunks():
    a, b = [], []
    for i, m in enumerate(d['mumble']):
        a.append((f'mumble{i}', m))
    for cat, scenes in d['combat'].items():
        for si, sc in enumerate(scenes):
            for li, (r, t, e) in enumerate(sc):
                a.append((f'{cat}{si}_{li}', (t, e)))
    for si, sc in enumerate(d['talk']):
        for li, (r, t, e) in enumerate(sc):
            b.append((f'talk{si}_{li}', (t, e)))
    return {'combat': a, 'talk': b}

if __name__ == '__main__':
    c = chunks()
    lang = 0 if sys.argv[2] == 'tr' else 1
    print('\n\n'.join(x[1][lang] for x in c[sys.argv[1]]))
