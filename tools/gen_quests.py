import hashlib
import sys as _sys
_sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import json
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/k2/quests/ftbquests/quests'


def qid(name):
    value = int(hashlib.sha1(('deadmeridian:' + name).encode()).hexdigest()[:16], 16) & 0x7FFFFFFFFFFFFFFF
    return '%016X' % max(value, 0x1000)


def snbt(value, indent=0):
    pad = '\t' * indent
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, float):
        return repr(value) + 'd'
    if isinstance(value, int):
        return str(value)
    if isinstance(value, tuple) and value[0] == 'L':
        return str(value[1]) + 'L'
    if isinstance(value, str):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, list):
        if not value:
            return '[ ]'
        return '[\n' + '\n'.join(pad + '\t' + snbt(v, indent + 1) for v in value) + '\n' + pad + ']'
    if isinstance(value, dict):
        if not value:
            return '{ }'
        return '{\n' + '\n'.join(pad + '\t' + (k if k.replace('_', '').isalnum() else json.dumps(k)) + ': ' + snbt(v, indent + 1) for k, v in value.items()) + '\n' + pad + '}'
    raise TypeError(value)


GUN = {'minecraft:custom_data': {'GunId': 'tacz:glock_17'}}

BOSSES = [
    ('meltdown', 'Erimiş', 'Meltdown', 'Nükleer Tesis, en alt kattaki reaktör salonu', 'Nuclear Facility, the reactor hall on the lowest floor', True,
     'Radyasyonla eriyen eski reaktör teknisyeni. Radyoaktif çamur fırlatır, yakınında durmak bile tehlikeli.',
     'A former reactor technician melting with radiation. Hurls radioactive sludge; even standing near it is dangerous.'),
    ('bulwark', 'Kalkanlı Dev', 'The Bulwark', 'Şehirler, ana caddeler ve meydanlar', 'Cities, main streets and plazas', True,
     'Kemikleri zırha dönmüş bir çevik kuvvet polisi. Kalkanıyla hücum eder, önden vurmak işe yaramaz.',
     'A riot officer whose bones turned into armor. Charges with his shield; hitting him from the front is useless.'),
    ('abomination', 'Ucube', 'The Abomination', 'Yakma Çukuru', 'The Burn Pit', True,
     'Yakılamayan cesetlerin birbirine kaynamasıyla oluşmuş dev. Yeri söküp fırlatır, şok dalgası yaratır.',
     'A giant welded together from bodies that were never burned. Tears up the ground and throws it, makes shockwaves.'),
    ('drifter', 'Avare', 'The Drifter', 'Terk Edilmiş Panayır', 'The Abandoned Fairground', True,
     'Hiç uyumayan avcı. Duvarlara tutunur, yakaladığını pençeleriyle art arda biçer; çığlığı aklını bulandırır.',
     'The hunter that never sleeps. Clings to walls, shreds whatever it catches with a flurry of claws; its scream clouds your mind.'),
    ('runaway', 'Firari', 'The Runaway', 'Karantina Duvarı Karakolu', 'The Quarantine Wall Outpost', True,
     'Duvarı aşıp virüsü dünyaya yayan ilk denek. Her yere tırmanır, yüksekten üstüne atlayıp seni yere çiviler. Canı azalınca koşucuları çağırır.',
     'The first subject to climb the wall and spread the virus. Climbs anything, pounces from above and pins you down. Calls runners when hurt.'),
    ('brood_mother', 'Kuluçka Ana', 'The Brood Mother', 'Kuluçkahane: hastalıklı toprak ve kuluçka keseleriyle kaplı enfekte bölge', 'The Hatchery: an infected zone of diseased ground and brood sacs', True,
     'Sırtındaki keselerden sürünen zombiler doğuran dev. Asit tükürür; canı azaldıkça keseleri patlar.',
     'A giant birthing crawlers from the sacs on her back. Spits acid; her sacs burst as she weakens.'),
    ('subject_zero', 'Denek Sıfır', 'Subject Zero', 'Kara Saha, yerin altındaki gizli tesis', 'The Black Site, a secret facility underground', True,
     'Virüsü ilk taşıyan insan. Düşünebiliyor. Işınlanır, zihinsel dalgasıyla seni kör eder ve çevredeki bütün zombileri üstüne salar.',
     'The first human carrier. It can think. Blinks around, blinds you with a psychic pulse and turns every zombie nearby against you.'),
]


CHALLENGES = [
    ('stench', 'minecraft:rotten_flesh', 'deadmeridian:bandage', 2,
     ('Leş Kokusu', 'Bir şişkinin patlamasıyla üstüne bulaşan leş kokusu etkisi bitene kadar hayatta kal. Bu süre boyunca bütün zombiler seni koklayıp gelir.'),
     ('The Stench', 'Survive until the stench from a bloater burst wears off. While it lasts, every zombie can smell you.')),
    ('pounce', 'minecraft:feather', 'deadmeridian:antidote', 1,
     ('Yukarıdan Gelen Ölüm', 'Yüksekten üstüne atlayan Firari\'nin saldırısından sağ kurtul.'),
     ('Death From Above', 'Survive a pounce from the Runaway leaping down on you.')),
    ('screamer', 'minecraft:bell', 'deadmeridian:first_aid_kit', 1,
     ('Sus Bakalım', 'Bir çığlıkçıyı çığlık atmadan, sürüyü üstüne çağırmadan öldür.'),
     ('Hush', 'Kill a screamer before it screams and calls the horde.')),
    ('runners', 'minecraft:sugar', 'deadmeridian:energy_drink', 3,
     ('Kaçamazsın', '3 koşucu zombi öldür.'),
     ('Outrun', 'Kill 3 runner zombies.')),
    ('blind', 'minecraft:ender_eye', 'deadmeridian:smoke_grenade', 2,
     ('Sessiz Av', 'Bir kör zombiyi sana saldıramadan alt et.'),
     ('Silent Hunt', 'Take down a blind zombie before it can hit you.')),
    ('crawler', 'deadmeridian:sledgehammer', 'deadmeridian:molotov', 2,
     ('Yere Çivile', 'Bir sürünen zombiyi balyozla öldür.'),
     ('Flatten', 'Kill a crawler with a sledgehammer.')),
    ('spitter', 'minecraft:spyglass', 'deadmeridian:iodine_pills', 3,
     ('Uzak Dur', 'Bir tükürgeni en az 24 blok uzaktan öldür.'),
     ('Keep Your Distance', 'Kill a spitter from at least 24 blocks away.')),
    ('snare', 'minecraft:iron_sword', 'deadmeridian:pipe_bomb', 2,
     ('Tek Vuruş', 'Bir kapanı tek vuruşta öldür.'),
     ('One Hit', 'Kill a snare with a single hit.')),
]

STORY_TR = [
    '&6Meridyen&r, devlet destekli gizli bir biyolojik silah programıydı.',
    '',
    'Virüs ölümcül hastalığı olan gönüllüler üzerinde denendi. Ama her hastalıkla farklı birleşti: mide kanseri olan denek asit tükürmeye başladı, diğerleri bambaşka canavarlara dönüştü. Geliştirilen tedavi mutasyona uğrayanlarda işe yaramadı.',
    '',
    'Obez bir denek şişip patladı ve laboratuvarın duvarını yıktı. Denekler kaçtı. Hükümet bölgeyi beton duvarlarla çevirip içeride kalanları gözden çıkardı.',
    '',
    'Ta ki duvarlara tırmanabilen bir denek, &cFirari&r, karantinayı aşana kadar. Bir hafta içinde kıta, bir ay içinde bütün dünya düştü.',
    '',
    'Hikâyeyi okuduysan işaretle ve hayatta kalmaya başla.']
STORY_EN = [
    '&6Meridian&r was a secret, state-funded bioweapon program.',
    '',
    'The virus was tested on volunteers with terminal illnesses. But it merged differently with every disease: the subject with stomach cancer began spitting acid, others turned into entirely different monsters. The cure that was developed did nothing for the mutated.',
    '',
    'An obese subject swelled, burst and tore down the lab wall. The subjects escaped. The government sealed the region with concrete walls and wrote off everyone inside.',
    '',
    'Until a subject that could climb walls, &cthe Runaway&r, broke the quarantine. Within a week the continent fell, within a month the whole world.',
    '',
    'Tick the box once you have read the story, and start surviving.']


def build():
    chapter_id = qid('chapter/story')
    quests = []
    lang = {'tr_tr': {}, 'en_us': {}}

    def text(obj, oid, key, tr, en):
        lang['tr_tr']['%s.%s.%s' % (obj, oid, key)] = tr
        lang['en_us']['%s.%s.%s' % (obj, oid, key)] = en

    def quest(name, x, y, icon, tasks, deps=(), shape='', size=1.0, rewards=()):
        i = qid('quest/' + name)
        q = {'id': i, 'x': float(x), 'y': float(y), 'icon': {'id': icon}, 'tasks': tasks, 'rewards': list(rewards)}
        if deps:
            q['dependencies'] = [qid('quest/' + d) for d in deps]
        if shape:
            q['shape'] = shape
        if size != 1.0:
            q['size'] = float(size)
        quests.append(q)
        return i

    def adv(name, path):
        return {'id': qid('task/' + name), 'type': 'advancement', 'advancement': 'deadmeridian:story/' + path, 'criterion': ''}

    def item_reward(name, item, count):
        return {'id': qid('reward/' + name), 'type': 'item', 'item': {'id': item, 'count': 1}, 'count': count}

    i = quest('story', 0, 0, 'deadmeridian:dna_subject_zero', [{'id': qid('task/story'), 'type': 'checkmark'}], shape='gear', size=2.0)
    text('quest', i, 'title', 'Meridyen Salgını', 'The Meridian Outbreak')
    text('quest', i, 'quest_subtitle', 'Her şey nasıl başladı', 'How it all began')
    text('quest', i, 'quest_desc', STORY_TR, STORY_EN)
    for n, (key, icon, reward, count, tr, en) in enumerate(CHALLENGES):
        col, row = n % 4, n // 4
        tasks = [adv('challenge_' + key, 'challenge_' + key)]
        if key == 'runners':
            tasks = [{'id': qid('task/kill_runners'), 'type': 'kill', 'entity': 'deadmeridian:runner', 'value': ('L', 3)}]
        i = quest('challenge_' + key, 3.0 + col * 1.6, -1.6 + row * 3.2, icon, tasks, deps=['story'], rewards=[item_reward('challenge_' + key, reward, count)])
        text('quest', i, 'title', tr[0], en[0])
        text('quest', i, 'quest_desc', [tr[1]], [en[1]])
    i = quest('find_file', -4.5, 0, 'deadmeridian:classified_file', [{'id': qid('task/find_file'), 'type': 'item', 'item': {'id': 'deadmeridian:classified_file', 'count': 1}, 'consume_items': False}],
              deps=['story'], shape='diamond', size=1.5)
    text('quest', i, 'title', 'ÇOK GİZLİ Dosyayı Bul', 'Find the TOP SECRET File')
    text('quest', i, 'quest_desc', [
        'Mühürlü dosya üç yerde olabilir:', '',
        '&eAraştırma Tesisi&r: giriş binasındaki ofiste bir sandıkta her zaman bir dosya var.',
        '&eNükleer Tesis&r: füze silosunun ilk alt katındaki asansör lobisinde her zaman bir dosya var. Boss\'u yenmen gerekmez.',
        '&eKara Saha&r: giriş binasındaki telsiz odasında bir sandıkta yarı yarıya ihtimalle bir dosya olur.'], [
        'The sealed file can be in three places:', '',
        '&eResearch Facility&r: a chest in the office of the entrance building always holds one.',
        '&eNuclear Facility&r: the elevator lobby on the first underground floor of the missile silo always holds one. You do not need to beat the boss.',
        '&eBlack Site&r: a chest in the radio room of the entrance building holds one half of the time.'])
    i = quest('read_file', -7.0, 0, 'minecraft:written_book', [adv('read_file', 'classified')], deps=['find_file'], shape='diamond', size=1.5)
    text('quest', i, 'title', 'Gizli Dosyayı Oku', 'Read the Classified File')
    text('quest', i, 'quest_desc', [
        'Dosyayı sağ tıklayarak aç ve oku. Son sayfada profesörün bulunduğu araştırma merkezinin koordinatları var; &9[Haritada işaretle]&r yazısına tıklarsan ekranında bir işaret belirir.'], [
        'Right-click the file to open and read it. The last page holds the coordinates of the professor\'s research center; click &9[Mark on screen]&r to get a marker.'])
    for n, (boss, tr, en, loc_tr, loc_en, built, abil_tr, abil_en) in enumerate(BOSSES):
        y = (n - 3) * 1.6
        tasks = [{'id': qid('task/item_' + boss), 'type': 'item', 'item': {'id': 'deadmeridian:dna_' + boss, 'count': 1}, 'consume_items': False}]
        i = quest('dna_' + boss, -10.0, y, 'deadmeridian:dna_' + boss, tasks, deps=['read_file'])
        note_tr = [] if built else ['', '&7Bu bölge yakında eklenecek. O zamana kadar ' + tr + ' sürü gecelerinde ortaya çıkabilir.&r']
        note_en = [] if built else ['', '&7This area is coming soon. Until then ' + en + ' may show up on horde nights.&r']
        text('quest', i, 'title', tr, en)
        text('quest', i, 'quest_subtitle', loc_tr, loc_en)
        text('quest', i, 'quest_desc', ['&6Nerede:&r ' + loc_tr, '', abil_tr, '', 'Onu öldür ve düşürdüğü parlayan &dDNA örneğini&r al.'] + note_tr,
             ['&6Where:&r ' + loc_en, '', abil_en, '', 'Kill it and pick up the glowing &dDNA sample&r it drops.'] + note_en)
    i = quest('cure', -13.0, 0, 'deadmeridian:meridian_serum', [adv('cure', 'cure')], deps=['dna_' + b[0] for b in BOSSES], shape='gear', size=2.0)
    text('quest', i, 'title', 'Meridyen Serumu', 'The Meridian Serum')
    text('quest', i, 'quest_desc', [
        'Yedi DNA örneğini de profesöre teslim et ve hikâyenin tamamını dinle. Tedavi hazır olduğunda ilk doz senin.'], [
        'Deliver all seven DNA samples to the professor and hear the whole story. When the cure is ready, the first dose is yours.'])

    chapter = {'default_hide_dependency_lines': False, 'default_quest_shape': '', 'filename': 'story', 'group': '', 'icon': {'id': 'deadmeridian:dna_subject_zero'},
               'id': chapter_id, 'order_index': 1, 'quest_links': [], 'quests': quests}
    text('chapter', chapter_id, 'title', 'Meridyen', 'Meridian')
    text('chapter', chapter_id, 'chapter_subtitle', ['Salgının hikâyesi'], ['The story of the outbreak'])
    text('file', '0000000000000001', 'title', 'Dead Meridian', 'Dead Meridian')
    os.makedirs(os.path.join(OUT, 'chapters'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'lang'), exist_ok=True)
    for old in os.listdir(os.path.join(OUT, 'chapters')):
        os.remove(os.path.join(OUT, 'chapters', old))
    open(os.path.join(OUT, 'chapters', 'story.snbt'), 'w', encoding='utf-8').write(snbt(chapter) + '\n')
    from quest_chapters import chapters
    for ch in chapters(qid):
        cid = qid('chapter/' + ch['key'])
        cq = []
        for e in ch['quests']:
            key = ch['key'] + '/' + e['name']
            kind = e['task'][0]
            task = {'id': qid('task/' + key), 'type': kind}
            if kind == 'item':
                task.update({'item': {'id': e['task'][1], 'count': 1}, 'count': ('L', e['task'][2]), 'consume_items': False})
            elif kind == 'kill':
                task.update({'entity': e['task'][1], 'entityTypeTag': 'deadmeridian:zombies', 'value': ('L', e['task'][2])})
            elif kind == 'slay':
                task.update({'type': 'kill', 'entity': e['task'][1], 'value': ('L', e['task'][2])})
            elif kind == 'structure':
                task['structure'] = e['task'][1]
            elif kind == 'advancement':
                task.update({'advancement': e['task'][1], 'criterion': ''})
            tasks = [task]
            if kind == 'items':
                tasks = [{'id': qid('task/%s/%s' % (key, i)), 'type': 'item', 'item': {'id': i, 'count': 1}, 'count': ('L', 1), 'consume_items': False} for i in e['task'][1]]
            if e['task'][1:2] == ('tacz:modern_kinetic_gun',):
                task['item']['components'] = GUN
            entry = {'id': qid('quest/' + key), 'x': float(e['x']), 'y': float(e['y']), 'icon': dict({'id': e['icon']}, **({'components': GUN} if e['icon'] == 'tacz:modern_kinetic_gun' else {})), 'tasks': tasks, 'rewards': []}
            if e['deps']:
                entry['dependencies'] = [qid('quest/' + ch['key'] + '/' + d) for d in e['deps']]
            if e['reward']:
                entry['rewards'] = [{'id': qid('reward/' + key), 'type': 'item', 'item': {'id': e['reward'][0], 'count': 1}, 'count': e['reward'][1]}]
            if e['shape']:
                entry['shape'] = e['shape']
            if e['size'] != 1.0:
                entry['size'] = float(e['size'])
            cq.append(entry)
            text('quest', entry['id'], 'title', e['title'][0], e['title'][1])
            text('quest', entry['id'], 'quest_desc', e['desc'][0], e['desc'][1])
        body = {'default_hide_dependency_lines': False, 'default_quest_shape': '', 'filename': ch['key'], 'group': '', 'icon': {'id': ch['icon']},
                'id': cid, 'order_index': ch['order'], 'quest_links': [], 'quests': cq}
        text('chapter', cid, 'title', ch['title'][0], ch['title'][1])
        text('chapter', cid, 'chapter_subtitle', [ch['subtitle'][0]], [ch['subtitle'][1]])
        open(os.path.join(OUT, 'chapters', ch['key'] + '.snbt'), 'w', encoding='utf-8').write(snbt(body) + '\n')
    data = {'default_autoclaim_rewards': 'disabled', 'default_consume_items': False, 'default_quest_disable_jei': False, 'default_quest_shape': 'circle',
            'default_reward_team': False, 'disable_gui': False, 'drop_loot_crates': False, 'emergency_items_cooldown': 300, 'grid_scale': 0.5,
            'icon': {'id': 'deadmeridian:dna_subject_zero'}, 'lock_message': '', 'pause_game': False, 'progression_mode': 'flexible', 'version': 13}
    open(os.path.join(OUT, 'data.snbt'), 'w', encoding='utf-8').write(snbt(data) + '\n')
    for loc, table in lang.items():
        open(os.path.join(OUT, 'lang', loc + '.snbt'), 'w', encoding='utf-8').write(snbt(table) + '\n')
    print('quests', len(quests))

build()
