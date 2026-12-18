import json
import math
import os
import re
import subprocess

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'res')
TAG = re.compile(r'\[[^\]]*\]\s*')

COMBAT = {
    'contact': [
        [(0, 'Temas! Saat on ikide!', 'Contact! Twelve o\'clock!'), (1, 'Ateş serbest!', 'Weapons free!')],
        [(0, '[shouting] Ateş altındayız! Siper alın!', '[shouting] Taking fire! Get to cover!'), (1, 'Baskı ateşi açıyorum!', 'Laying down suppressing fire!')],
    ],
    'spot': [
        [(0, '[whispering] Hareket var, kuzeydoğu.', '[whispering] Movement, northeast.'), (1, '[whispering] Gözüm üzerinde.', '[whispering] Eyes on.')],
    ],
    'ally_down': [
        [(0, '[shouting] Adam vuruldu! Sıhhiye!', '[shouting] Man down! Medic!')],
        [(0, 'Kayıp verdik! Mevzileri koruyun!', 'We have a casualty! Hold your positions!')],
    ],
    'reload': [
        [(0, 'Şarjör değiştiriyorum!', 'Reloading!')],
        [(0, 'Örtün beni!', 'Cover me!')],
    ],
    'lost': [
        [(0, 'Hedef kayboldu.', 'Lost visual.'), (1, 'Bölgeyi tarayın.', 'Sweep the area.')],
    ],
    'zombies': [
        [(0, '[shouting] Enfekteler yaklaşıyor!', '[shouting] Infected inbound!'), (1, 'Kafaya nişan alın!', 'Aim for the head!')],
    ],
    'retreat': [
        [(0, '[shouting] Geri çekiliyoruz! Hareket, hareket!', '[shouting] Fall back! Move, move!')],
    ],
    'victory': [
        [(0, 'Bölge temiz.', 'Area secure.'), (1, 'Anlaşıldı.', 'Copy that.')],
    ],
}

TALK = [
    [(0, 'Merkezden haber var mı?', 'Any word from command?'), (1, 'Telsiz üç gündür sessiz.', 'Radio\'s been dead for three days.')],
    [(0, 'Mühimmat durumu?', 'Ammo status?'), (1, 'İki şarjör, bir de dua.', 'Two mags and a prayer.'), (0, '[laughs] Yeter de artar.', '[laughs] That\'ll do.')],
    [(0, 'Nöbet değişimi ne zaman?', 'When\'s the shift change?'), (1, 'Gün batımında. Sabret, asker.', 'At sundown. Hang in there, soldier.')],
    [(0, 'Sivilleri koruyoruz, unutma.', 'We protect civilians. Don\'t forget that.'), (1, 'Emredersiniz, komutanım.', 'Yes, sir.')],
    [(0, 'Ailemden hâlâ haber alamadım.', 'Still no word from my family.'), (1, 'Hiçbirimiz alamadık.', 'None of us have.'), (2, 'Dik durun. Görev sürüyor.', 'Stand tall. The mission continues.')],
    [(0, "Firari'nin karantina duvarını aştığı gece nöbetteydim.", 'I was on watch the night the Runaway got over the quarantine wall.'), (1, 'O gece hepimiz bir şey kaybettik. Konuşmayalım.', "We all lost something that night. Let's not talk about it.")],
    [(0, "Kara Saha'dan gelen son telsiz kaydını dinledin mi?", 'Did you hear the last radio log from the Black Site?'), (1, 'Dinledim. Yerin altındaki şey düşünebiliyormuş.', "I did. Whatever's down there can think.")],
]

MUMBLE = [
    ('Gözünü dört aç.', 'Stay sharp.'),
    ('Sektör temiz.', 'Sector clear.'),
    ('Bu postallar beni öldürecek.', 'These boots are killing me.'),
    ('[sighs] Bir kahve olsa...', '[sighs] What I\'d give for a coffee...'),
    ('Telsiz kontrolü... Cevap yok.', 'Radio check... Nothing.'),
]

PAIN = [
    ('[pained grunt] Ugh!', '[pained grunt] Ugh!'),
    ('[groans in pain] Ah!', '[groans in pain] Agh!'),
    ('[sharp cry] Vuruldum!', '[sharp cry] I\'m hit!'),
]

PLAYER = {
    'greet': [('Sivil, sakin ol. Burada güvendesin.', 'Easy, civilian. You\'re safe here.'),
              ('Bir hayatta kalan daha. Seni görmek güzel.', 'Another survivor. Good to see you.')],
    'chat': [('Güvenli bölgeler hâlâ ayakta. Kurallara uy, yeter.', 'The safe zones still stand. Just follow the rules.'),
             ('Haydut görürsen bize haber ver.', 'If you see bandits, you report to us.'),
             ('Geceleri dışarıda dolaşma. Gece timi bile zorlanıyor.', 'Don\'t roam at night. Even the night team struggles.'),
             ('Şehirlerden uzak dur. Oralar artık onların.', 'Stay out of the cities. They belong to the dead now.')],
    'hostile': [('[shouting] Düşman! Sivil bize ateş açtı!', '[shouting] Hostile! The civilian opened fire!'),
                ('Bu büyük bir hataydı.', 'That was a big mistake.')],
}


def keys():
    out = []
    dialogue = {'combat': {}, 'talk': [], 'mumble': []}
    for event, scenes in COMBAT.items():
        dialogue['combat'][event] = []
        for si, scene in enumerate(scenes):
            row = []
            for li, (role, tr, en) in enumerate(scene):
                key = '%s%d_%d' % (event, si, li)
                out.append((key, (tr, en)))
                row.append([role, key])
            dialogue['combat'][event].append(row)
    for si, scene in enumerate(TALK):
        row = []
        for li, (role, tr, en) in enumerate(scene):
            key = 'talk%d_%d' % (si, li)
            out.append((key, (tr, en)))
            row.append([role, key])
        dialogue['talk'].append(row)
    for i, pair in enumerate(MUMBLE):
        out.append(('mumble%d' % i, pair))
        dialogue['mumble'].append('mumble%d' % i)
    for i, pair in enumerate(PAIN):
        out.append(('pain%d' % i, pair))
    for cat, lines in PLAYER.items():
        for i, pair in enumerate(lines):
            out.append(('%s%d' % (cat, i), pair))
    return out, dialogue


def clean(text):
    return TAG.sub('', text).strip()


if __name__ == '__main__':
    out, dialogue = keys()
    durations = {}
    base = os.path.join(ROOT, 'assets', 'deadmeridian', 'sounds', 'soldier')
    if os.path.isdir(base):
        for lang in os.listdir(base):
            for v in os.listdir(os.path.join(base, lang)):
                for f in os.listdir(os.path.join(base, lang, v)):
                    p = os.path.join(base, lang, v, f)
                    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout or 2)
                    durations[f[:-4]] = max(durations.get(f[:-4], 0), math.ceil(d * 20))
    for key, pair in out:
        durations.setdefault(key, max(20, len(clean(pair[0])) * 2))
    dialogue['duration'] = durations
    dialogue['player'] = {cat: len(lines) for cat, lines in PLAYER.items()}
    os.makedirs(os.path.join(ROOT, 'data', 'deadmeridian', 'soldier'), exist_ok=True)
    json.dump(dialogue, open(os.path.join(ROOT, 'data', 'deadmeridian', 'soldier', 'dialogue.json'), 'w'), indent=1)
    for lang, idx in (('tr_tr', 0), ('en_us', 1)):
        path = os.path.join(ROOT, 'assets', 'deadmeridian', 'lang', lang + '.json')
        data = json.load(open(path))
        for key, pair in out:
            data['subtitles.deadmeridian.soldier.' + key] = clean(pair[idx])
        json.dump(data, open(path, 'w'), ensure_ascii=False, indent=2)
    print(len(out), 'soldier lines', sum(len(p[0]) for _, p in out), 'chars tr')
