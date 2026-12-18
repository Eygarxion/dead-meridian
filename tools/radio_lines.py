import json
import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'res', 'assets', 'deadmeridian')

LINES = [
    ("[serious] Bu bir acil durum yayınıdır. Lütfen evlerinizden çıkmayın.", "[serious] This is an emergency broadcast. Please stay in your homes."),
    ("[serious] İkinci bir emre kadar sokağa çıkma yasağı uygulanmaktadır.", "[serious] A curfew is in effect until further notice."),
    ("Enfekte kişilerle kesinlikle temas kurmayın.", "Avoid all contact with infected individuals."),
    ("Hastaneler doldu. Lütfen hastanelere gitmeyin.", "Hospitals are full. Do not go to the hospitals."),
    ("Ordu, şehre giden tüm yolları kapatmıştır.", "The army has sealed all roads into the city."),
    ("[urgent] Isırılan yakınlarınızı derhal izole edin.", "[urgent] If a loved one has been bitten, isolate them immediately."),
    ("Tahliye konvoyları... [pause] iptal edilmiştir.", "Evacuation convoys have been... [pause] cancelled."),
    ("[somber] Bu, ülkemizin sonu olabilir.", "[somber] This may be the end of our nation."),
    ("Kapılarınızı kilitleyin. Işıklarınızı kapatın.", "Lock your doors. Turn off your lights."),
    ("Su ve yiyeceklerinizi idareli kullanın.", "Ration your food and water."),
    ("[urgent] Tekrar ediyorum: Ölüler yürüyor. Onlara yaklaşmayın.", "[urgent] I repeat: the dead are walking. Do not approach them."),
    ("Bu yayını duyuyorsanız... [pause] hâlâ umut var.", "If you can hear this broadcast... [pause] there is still hope."),
    ("Hükümetten hâlâ bir açıklama yapılmadı.", "There is still no statement from the government."),
    ("[voice trembling] Bu, son yayınımız olabilir. Hepinize iyi şanslar.", "[voice trembling] This may be our last broadcast. Good luck to you all."),
]


def plain(text):
    import re
    return re.sub(r'\s*\[[^\]]*\]\s*', ' ', text).strip()


def duration(path):
    if not os.path.exists(path):
        return 4.0
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout
    return round(float(out.strip()), 2)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'items':
        lang = sys.argv[2]
        print(json.dumps([['radio%d' % i, pair[0 if lang == 'tr' else 1]] for i, pair in enumerate(LINES)], ensure_ascii=False))
        sys.exit()
    data = {}
    for li, lang in enumerate(('tr', 'en')):
        data[lang] = [{'text': plain(pair[li]), 'seconds': duration(os.path.join(ROOT, 'sounds', 'radio', lang, '%d.ogg' % i))} for i, pair in enumerate(LINES)]
    os.makedirs(os.path.join(ROOT, 'radio'), exist_ok=True)
    json.dump(data, open(os.path.join(ROOT, 'radio', 'broadcasts.json'), 'w'), ensure_ascii=False, indent=1)
    print('written', sum(len(v) for v in data.values()))
