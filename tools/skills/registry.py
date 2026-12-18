import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import tree

SLOTS = ['Kök', '2. halka', '2. halka', '3. halka', '3. halka', '3. halka', '4. halka', '4. halka', '5. halka', 'Gelişmiş', 'Köprü']
HEAD = '''# Dead Meridian – Yetenek Ağacı Kaydı

Kaynak: `tools/skills/tree.py` (veri + dil), `tools/skills/icons.py` (simgeler), `tools/skills/registry.py` (bu belge). Elle düzenleme yerine üreticiyi değiştir.

## Yapı
- Pufferfish's Skills 0.19.2, tek kategori `deadmeridian:survivor`. 66 yetenek, halka düzeni, ücretsiz yetenek yok.
- Altı dal (saat yönünde): Kasap, Dayanıklılık, Hayatta Kalma, Teknisyen, Nişancı, Gölge. Dal başına 10 düğüm: kök → 2 → 3 → 2 → 1 → gelişmiş yetenek. Komşu dallar arasında 6 köprü yeteneği.
- Maliyet: iç halkalar ve köprüler 1, beşinci halka 2, gelişmiş yetenek 3 puan. Hepsi %d puan; oyuncunun %d puanı var (`level_limit` ve `spent_points_limit`).
- Altı gelişmiş yetenek birbirine `exclusive` bağlı: biri alınınca diğer beşi kilitlenir. Adlarının yanında altın renkli "(Gelişmiş yetenek)" yazar.
- XP: seviye başına `60 + 6 × seviye²`, %d seviye toplam %d XP. Kaynaklar: zombi `max(1, floor(maksCan/25))`, haydut 3, asker 4; chunk başına 40 öldürme / 600 sn.
- Özel öznitelikler: `fuel_economy`, `bloodlust`, `last_stand`, `steady_aim`, `ghost`; kod `skill/Capstones.java`, `skill/SkillGuns.java`, araç yakıtı `Motorcycle`/`Aircraft`.
- Çömelme isteyen her şey sürünmeyi de (TaCZ, Z tuşu) sayar: `world/Stealth.low`.
- Hareket hızı bonusu Juggernaut giyiliyken de işler (setin yavaşlatmasını kısmen dengeler).
- Örs onarımı yetenekleri kaldırıldı (modun silahları örste onarılmıyor).
- İkinci Şans eşyası bütün puanları iade eder (`compat/SkillReset`).
'''


def main():
    lang = json.load(open(tree.LANG + 'tr_tr.json', encoding='utf-8'))
    nodes = tree.nodes()
    total = sum(n['cost'] for n in nodes)
    xp = sum(60 + 6 * level ** 2 for level in range(tree.POINTS))
    out = [HEAD % (total, tree.POINTS, tree.POINTS, xp)]
    for key, name, _, _, _ in tree.SECTORS:
        out += ['## ' + name, '', '| Konum | Puan | Yetenek | Etki |', '|---|---|---|---|']
        for n in nodes:
            if n['sector'] == key:
                k = 'skill.deadmeridian.' + n['id']
                out.append('| %s | %d | %s (`%s`) | %s |' % (SLOTS[n['slot']], n['cost'], lang[k], n['id'], lang[k + '.desc'].replace('%%', '%')))
        out.append('')
    open('SKILL_TREE_REGISTRY.md', 'w', encoding='utf-8').write('\n'.join(out))


if __name__ == '__main__':
    main()
