import json
import os

BOSS = {'meltdown': ('Erimiş', 'Meltdown'), 'bulwark': ('Kalkanlı Dev', 'The Bulwark'), 'abomination': ('Ucube', 'The Abomination'),
        'drifter': ('Avare', 'The Drifter'), 'runaway': ('Firari', 'The Runaway'), 'brood_mother': ('Kuluçka Ana', 'The Brood Mother'),
        'subject_zero': ('Denek Sıfır', 'Subject Zero')}

L = {
    'entity.deadmeridian.professor': ('Prof. Dr. Halil Aydemir', 'Prof. Dr. Halil Aydemir'),
    'entity.deadmeridian.runaway': ('Firari', 'The Runaway'),
    'entity.deadmeridian.brood_mother': ('Kuluçka Ana', 'The Brood Mother'),
    'entity.deadmeridian.subject_zero': ('Denek Sıfır', 'Subject Zero'),
    'item.deadmeridian.professor_spawn_egg': ('Profesör Çağırma Yumurtası', 'Professor Spawn Egg'),
    'item.deadmeridian.classified_file': ('ÇOK GİZLİ Dosya', 'TOP SECRET File'),
    'item.deadmeridian.meridian_serum': ('Meridyen Serumu', 'Meridian Serum'),
    'tooltip.deadmeridian.dna': ('Profesör Aydemir\'e teslim et.', 'Deliver it to Professor Aydemir.'),
    'tooltip.deadmeridian.serum': ('Isırık enfeksiyonuna karşı kalıcı bağışıklık sağlar.', 'Grants permanent immunity to bite infection.'),
    'tooltip.deadmeridian.classified': ('Mühürlü bir dosya. Açmak için sağ tıkla.', 'A sealed file. Right-click to open.'),
    'message.deadmeridian.serum': ('Damarlarında serin bir şey dolaşıyor... Artık enfeksiyona bağışıksın.', 'Something cold runs through your veins... You are now immune to the infection.'),
    'message.deadmeridian.waypoint_on': ('Araştırma merkezi haritada işaretlendi.', 'The research center has been marked.'),
    'message.deadmeridian.waypoint_off': ('İşaret kaldırıldı.', 'Marker removed.'),
    'command.deadmeridian.professorzone.found': ('Profesörün bölgesi: X %s, Z %s', 'Professor zone: X %s, Z %s'),
    'command.deadmeridian.professorzone.none': ('Bu dünyada profesör bölgesi yok.', 'This world has no professor zone.'),
    'gui.deadmeridian.professor.talk': ('Konuş', 'Talk'),
    'gui.deadmeridian.professor.greet': ('Selam ver', 'Greet'),
    'gui.deadmeridian.professor.deliver': ('DNA Teslim Et', 'Deliver DNA'),
    'gui.deadmeridian.professor.subtitle': ('Proje Meridyen Başkanı', 'Head of Project Meridian'),
    'gui.deadmeridian.professor.progress': ('Teslim edilen DNA: %s/%s', 'DNA delivered: %s/%s'),
    'gui.deadmeridian.professor.busy': ('Profesör konuşuyor...', 'The professor is talking...'),
    'sign.deadmeridian.lab.1': ('AYDEMİR', 'AYDEMIR'),
    'sign.deadmeridian.lab.2': ('ARAŞTIRMA', 'RESEARCH'),
    'sign.deadmeridian.lab.3': ('MERKEZİ', 'CENTER'),
    'sign.deadmeridian.lab.4': ('Yetkili personel', 'Authorized staff'),
    'sign.deadmeridian.classified.1': ('ÇOK GİZLİ', 'TOP SECRET'),
    'sign.deadmeridian.classified.2': ('Arşiv odası', 'Archive room'),
    'sign.deadmeridian.classified.3': ('Yetkisiz giriş', 'Unauthorized'),
    'sign.deadmeridian.classified.4': ('yasaktır', 'entry forbidden'),
    'book.deadmeridian.classified.page1': ('§4§lÇOK GİZLİ§r\n\n§lPROJE MERİDYEN§r\nDurum Raporu No. 47\n\nBu belgeyi okuyan yetkisiz kişiler sorgusuz gözaltına alınacaktır.',
                                           '§4§lTOP SECRET§r\n\n§lPROJECT MERIDIAN§r\nStatus Report No. 47\n\nUnauthorized readers of this document will be detained without question.'),
    'book.deadmeridian.classified.page2': ('Meridyen, devlet destekli bir biyolojik silah programıydı.\n\nAmaç: düşman askerlerini hasta edip savaş dışı bırakan, kontrol edilebilir bir virüs.',
                                           'Meridian was a state-funded bioweapon program.\n\nGoal: a controllable virus that would sicken enemy soldiers and take them out of the fight.'),
    'book.deadmeridian.classified.page3': ('Denekler ölümcül hastalıkları olan gönüllülerdi.\n\nVirüs her hastalıkla farklı birleşti. Mide kanseri olan denek asit kusmaya başladı.',
                                           'The subjects were volunteers with terminal illnesses.\n\nThe virus merged differently with each disease. The subject with stomach cancer began spitting acid.'),
    'book.deadmeridian.classified.page4': ('Kemik, kas, sinir ve kan hastalıkları başka başka canavarlar doğurdu.\n\nGeliştirdiğimiz tedavi, mutasyona uğrayanlarda hiçbir işe yaramadı.',
                                           'Bone, muscle, nerve and blood diseases gave birth to different monsters.\n\nThe cure we developed did nothing for the mutated.'),
    'book.deadmeridian.classified.page5': ('Obez bir denek kontrolsüzce şişti ve patladı.\n\nPatlama laboratuvarın dış duvarını yıktı. Denekler gece boyunca kaçtı.',
                                           'An obese subject swelled uncontrollably and burst.\n\nThe blast tore down the outer wall of the lab. The subjects escaped during the night.'),
    'book.deadmeridian.classified.page6': ('Hükümet bölgeyi beton duvarlarla çevirdi. İçeride kalan herkes gözden çıkarıldı.\n\nDuvarların yeterli olacağı düşünüldü.',
                                           'The government sealed the region with concrete walls. Everyone left inside was written off.\n\nThe walls were thought to be enough.'),
    'book.deadmeridian.classified.page7': ('Yanıldık.\n\nTırmanabilen bir denek, §lFİRARİ§r, duvarı aştı. Bir hafta içinde virüs bütün kıtaya, bir ay içinde bütün dünyaya yayıldı.',
                                           'We were wrong.\n\nA subject that could climb, §lTHE RUNAWAY§r, crossed the wall. Within a week the virus covered the continent, within a month the world.'),
    'book.deadmeridian.classified.last': ('Proje başkanı Prof. Dr. Halil Aydemir hayatta.\n\nDevlet destekli araştırma merkezinin koordinatları:',
                                          'Project lead Prof. Dr. Halil Aydemir is alive.\n\nCoordinates of the state-backed research center:'),
    'book.deadmeridian.classified.mark': ('[Haritada işaretle]', '[Mark on screen]'),
    'book.deadmeridian.classified.mark_hover': ('İşareti açmak ya da kapatmak için tıkla', 'Click to toggle the marker'),
    'advancements.deadmeridian.story.root.title': ('Proje Meridyen', 'Project Meridian'),
    'advancements.deadmeridian.story.root.description': ('Kıyametin ardındaki gerçeği öğren.', 'Learn the truth behind the apocalypse.'),
    'advancements.deadmeridian.story.classified.title': ('Çok Gizli', 'Top Secret'),
    'advancements.deadmeridian.story.classified.description': ('Gizli dosyayı aç.', 'Open the classified file.'),
    'advancements.deadmeridian.story.met_professor.title': ('Huysuz Profesör', 'The Grumpy Professor'),
    'advancements.deadmeridian.story.met_professor.description': ('Prof. Aydemir ile tanış.', 'Meet Professor Aydemir.'),
    'advancements.deadmeridian.story.cure.title': ('Meridyen Serumu', 'The Meridian Serum'),
    'advancements.deadmeridian.story.cure.description': ('Yedi DNA örneğini de teslim et.', 'Deliver all seven DNA samples.'),
    'advancements.deadmeridian.story.immune.title': ('Bağışık', 'Immune'),
    'advancements.deadmeridian.story.immune.description': ('Meridyen Serumu\'nu kullan.', 'Use the Meridian Serum.'),
}
for b, (tr, en) in BOSS.items():
    L['item.deadmeridian.dna_' + b] = ('DNA Örneği: ' + tr, 'DNA Sample: ' + en)
    L['advancements.deadmeridian.story.dna_%s.title' % b] = (tr + ' Örneği', en + ' Sample')
    L['advancements.deadmeridian.story.dna_%s.description' % b] = (tr + ' DNA\'sını profesöre teslim et.', 'Deliver the DNA of ' + en + ' to the professor.')

root = os.path.join(os.path.dirname(__file__), '..', 'res/assets/deadmeridian/lang')
for lang, i in (('tr_tr', 0), ('en_us', 1)):
    p = os.path.join(root, lang + '.json')
    d = json.load(open(p, encoding='utf-8'))
    for k, v in L.items():
        d[k] = v[i]
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(len(L))
