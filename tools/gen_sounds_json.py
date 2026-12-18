import json
import os
import re
import sys

MOB = os.path.join(os.path.dirname(__file__), '..', 'res', 'assets', 'deadmeridian', 'sounds', 'mob')
QUIET = {'ambient': 0.85, 'drag': 0.7}

groups = {}
for name in sorted(os.listdir(MOB)):
    stem = name[:-4]
    mob, kind = stem.split('_', 1)
    kind = re.sub(r'\d+$', '', kind)
    groups.setdefault((mob, kind), []).append(stem)

out = {}
for (mob, kind), files in groups.items():
    event = '%s.%s' % (mob, kind)
    entries = []
    for stem in files:
        entry = {'name': 'deadmeridian:mob/' + stem}
        if kind in QUIET:
            entry['volume'] = QUIET[kind]
        entries.append(entry)
    out[event] = {'sounds': entries}
    if event != 'infection.heartbeat':
        out[event]['subtitle'] = 'subtitles.deadmeridian.' + event


MISC = os.path.join(os.path.dirname(MOB), 'misc')
out['geiger.click'] = {'sounds': [{'name': 'deadmeridian:misc/' + n[:-4]} for n in sorted(os.listdir(MISC)) if n.startswith('geiger')]}

BANDIT = os.path.join(os.path.dirname(MOB), 'bandit')
if os.path.isdir(BANDIT):
    for lang in sorted(os.listdir(BANDIT)):
        for voice in sorted(os.listdir(os.path.join(BANDIT, lang))):
            for name in sorted(os.listdir(os.path.join(BANDIT, lang, voice))):
                key = name[:-4]
                event = 'bandit.%s.%s.%s' % (lang, voice, key)
                out[event] = {'sounds': [{'name': 'deadmeridian:bandit/%s/%s/%s' % (lang, voice, key)}]}
                if not key.startswith('pain'):
                    out[event]['subtitle'] = 'subtitles.deadmeridian.bandit.' + key


ALIASES = {
    'spitter.ambient': [('deadmeridian:mob/swollen_ambient1', 1.3, 0.8)],
    'spitter.charge': [('deadmeridian:mob/swollen_ambient1', 0.75, 1.0)],
    'spitter.spit': [('minecraft:mob/llama/spit1', 0.8, 1.0), ('minecraft:mob/llama/spit2', 0.8, 1.0)],
    'spitter.hurt': [('deadmeridian:mob/swollen_hurt1', 1.25, 1.0)],
    'spitter.death': [('deadmeridian:mob/swollen_death1', 1.2, 1.0)],
    'acid.splash': [('minecraft:random/fizz', 0.8, 0.9), ('minecraft:mob/slime/big1', 1.2, 0.6)],
    'snare.ambient': [('deadmeridian:mob/prowler_ambient1', 1.25, 0.8)],
    'snare.charge': [('minecraft:mob/slime/big1', 0.6, 1.0)],
    'snare.spit': [('minecraft:mob/llama/spit1', 0.6, 1.0), ('minecraft:mob/llama/spit2', 0.6, 1.0)],
    'snare.splat': [('minecraft:mob/slime/small1', 0.7, 1.0), ('minecraft:mob/slime/small2', 0.7, 1.0)],
    'snare.pull': [('minecraft:block/honeyblock/slide1', 0.7, 1.0), ('minecraft:block/honeyblock/slide3', 0.65, 1.0)],
    'snare.hurt': [('deadmeridian:mob/prowler_hurt1', 1.3, 1.0)],
    'snare.death': [('deadmeridian:mob/prowler_death1', 1.2, 1.0)],
    'drifter.ambient': [('deadmeridian:mob/screamer_sob1', 0.75, 0.9), ('deadmeridian:mob/screamer_sob2', 0.75, 0.9), ('deadmeridian:mob/screamer_sob3', 0.75, 0.9)],
    'drifter.attack': [('deadmeridian:mob/runner_hurt1', 0.9, 1.0)],
    'drifter.shriek': [('deadmeridian:mob/screamer_hurt1', 0.8, 1.2), ('deadmeridian:mob/screamer_hurt2', 0.8, 1.2)],
    'drifter.leap': [('deadmeridian:mob/prowler_pounce1', 0.9, 1.0)],
    'drifter.cling': [('minecraft:mob/spider/step1', 0.7, 1.0), ('minecraft:mob/spider/step2', 0.7, 1.0)],
    'drifter.scream': [('deadmeridian:mob/screamer_scream1', 0.8, 1.0), ('deadmeridian:mob/screamer_scream2', 0.8, 1.0)],
    'drifter.hurt': [('deadmeridian:mob/screamer_hurt1', 0.85, 1.0), ('deadmeridian:mob/screamer_hurt2', 0.85, 1.0)],
    'drifter.death': [('deadmeridian:mob/screamer_scream3', 0.7, 1.0)],
    'meltdown.ambient': [('deadmeridian:mob/bulwark_ambient1', 0.8, 0.9)],
    'meltdown.attack': [('deadmeridian:mob/bulwark_slam1', 1.1, 1.0)],
    'meltdown.roar': [('deadmeridian:mob/abomination_roar1', 1.15, 1.0)],
    'meltdown.lob': [('minecraft:mob/slime/big1', 0.5, 1.0)],
    'meltdown.vent': [('minecraft:random/fizz', 0.5, 1.0)],
    'meltdown.hurt': [('deadmeridian:mob/bulwark_hurt1', 1.15, 1.0)],
    'meltdown.death': [('deadmeridian:mob/abomination_death1', 1.1, 1.0)],
    'runaway.ambient': [('deadmeridian:mob/prowler_ambient1', 0.8, 1.0)],
    'runaway.attack': [('deadmeridian:mob/runner_hurt1', 0.8, 1.0)],
    'runaway.screech': [('deadmeridian:mob/screamer_scream1', 0.7, 1.0)],
    'runaway.leap': [('deadmeridian:mob/prowler_pounce1', 0.8, 1.0)],
    'runaway.climb': [('minecraft:mob/spider/step1', 0.6, 1.0), ('minecraft:mob/spider/step2', 0.6, 1.0)],
    'runaway.hurt': [('deadmeridian:mob/prowler_hurt1', 0.8, 1.0)],
    'runaway.death': [('deadmeridian:mob/prowler_death1', 0.75, 1.0)],
    'brood_mother.ambient': [('deadmeridian:mob/swollen_ambient1', 0.7, 1.0)],
    'brood_mother.birth': [('minecraft:mob/slime/big1', 0.5, 1.0)],
    'brood_mother.spit': [('minecraft:mob/llama/spit1', 0.5, 1.0)],
    'brood_mother.step': [('minecraft:mob/slime/big2', 0.6, 0.6)],
    'brood_mother.hurt': [('deadmeridian:mob/swollen_hurt1', 0.75, 1.0)],
    'brood_mother.death': [('deadmeridian:mob/swollen_death1', 0.7, 1.0)],
    'subject_zero.ambient': [('deadmeridian:mob/screamer_sob1', 0.6, 0.8)],
    'subject_zero.pulse': [('minecraft:entity/warden/sonic_boom1', 0.8, 1.0)],
    'subject_zero.blink': [('minecraft:mob/endermen/portal', 1.2, 1.0)],
    'subject_zero.laugh': [('deadmeridian:mob/screamer_sob2', 0.6, 1.0)],
    'subject_zero.hurt': [('deadmeridian:mob/bulwark_hurt1', 1.2, 1.0)],
    'subject_zero.death': [('deadmeridian:mob/abomination_death1', 1.2, 1.0)],
    'raid.horde': [('deadmeridian:mob/abomination_roar1', 0.6, 1.0)],
}
for event, entries in ALIASES.items():
    if event not in out:
        out[event] = {'sounds': [{'name': n, 'pitch': p, 'volume': v} for n, p, v in entries],
                      'subtitle': 'subtitles.deadmeridian.' + event}


def music(files):
    return [dict({'name': 'deadmeridian:music/' + f, 'stream': True}, **({'weight': w} if w != 1 else {})) for f, w in files]


SOUNDS = os.path.dirname(MOB)
SURVIVOR = os.path.join(SOUNDS, 'survivor')
if os.path.isdir(SURVIVOR):
    for lang in sorted(os.listdir(SURVIVOR)):
        for voice in sorted(os.listdir(os.path.join(SURVIVOR, lang))):
            for name in sorted(os.listdir(os.path.join(SURVIVOR, lang, voice))):
                key = name[:-4]
                event = 'survivor.%s.%s.%s' % (lang, voice, key)
                out[event] = {'sounds': [{'name': 'deadmeridian:survivor/%s/%s/%s' % (lang, voice, key)}],
                              'subtitle': ('survivor.child.' if key.startswith('child_') else 'survivor.male.' if voice.startswith('m') else 'survivor.line.') + key}
PLAYER = os.path.join(SOUNDS, 'player')
if os.path.isdir(PLAYER):
    for lang in sorted(os.listdir(PLAYER)):
        for name in sorted(os.listdir(os.path.join(PLAYER, lang))):
            key = name[:-4]
            out['player.%s.%s' % (lang, key)] = {'sounds': [{'name': 'deadmeridian:player/%s/%s' % (lang, key)}],
                                                 'subtitle': 'subtitles.deadmeridian.player.say.' + key}
RADIO = os.path.join(SOUNDS, 'radio')
if os.path.isdir(RADIO):
    for lang in sorted(os.listdir(RADIO)):
        for name in sorted(os.listdir(os.path.join(RADIO, lang))):
            key = name[:-4]
            out['radio.%s.%s' % (lang, key)] = {'sounds': [{'name': 'deadmeridian:radio/%s/%s' % (lang, key), 'stream': True}]}
SOLDIER = os.path.join(SOUNDS, 'soldier')
if os.path.isdir(SOLDIER):
    for lang in sorted(os.listdir(SOLDIER)):
        for voice in sorted(os.listdir(os.path.join(SOLDIER, lang))):
            for name in sorted(os.listdir(os.path.join(SOLDIER, lang, voice))):
                key = name[:-4]
                out['soldier.%s.%s.%s' % (lang, voice, key)] = {'sounds': [{'name': 'deadmeridian:soldier/%s/%s/%s' % (lang, voice, key)}],
                                                               'subtitle': 'subtitles.deadmeridian.soldier.' + key}
BOSS = os.path.join(SOUNDS, 'boss')
if os.path.isdir(BOSS):
    for boss in sorted(os.listdir(BOSS)):
        kinds = {}
        for name in sorted(os.listdir(os.path.join(BOSS, boss))):
            kinds.setdefault(re.sub(r'\d+$', '', name[:-4]), []).append(name[:-4])
        for kind, files in kinds.items():
            entry = [{'name': 'deadmeridian:boss/%s/%s' % (boss, f), 'attenuation_distance': 48} for f in files]
            out['%s.%s' % (boss, kind)] = {'sounds': entry, 'subtitle': 'subtitles.deadmeridian.%s.%s' % (boss, kind)}
PROFESSOR = os.path.join(SOUNDS, 'professor')
if os.path.isdir(PROFESSOR):
    for lang in sorted(os.listdir(PROFESSOR)):
        for name in sorted(os.listdir(os.path.join(PROFESSOR, lang))):
            key = name[:-4]
            out['professor.%s.%s' % (lang, key)] = {'sounds': [{'name': 'deadmeridian:professor/%s/%s' % (lang, key), 'attenuation_distance': 24}]}
TURRET = os.path.join(SOUNDS, 'turret')
if os.path.isdir(TURRET):
    for kind in ('hmg', 'aa'):
        files = sorted(n[:-4] for n in os.listdir(TURRET) if n.startswith(kind))
        out['turret.' + kind] = {'sounds': [{'name': 'deadmeridian:turret/' + n, 'attenuation_distance': 96 if kind == 'aa' else 72} for n in files],
                                 'subtitle': 'subtitles.deadmeridian.turret.' + kind}
if os.path.exists(os.path.join(SOUNDS, 'misc', 'infected.ogg')):
    out['player.infected'] = {'sounds': [{'name': 'deadmeridian:misc/infected'}], 'subtitle': 'subtitles.deadmeridian.player.infected'}


out['music.calm'] = {'sounds': music([('last_light', 1), ('dust_road', 1)])}
out['music.tense'] = {'sounds': music([('run', 1), ('pursuit', 1)])}
out['music.raid'] = {'sounds': music([('pursuit', 1), ('run', 1)])}
out['music.horde'] = {'sounds': music([('pursuit', 1), ('run', 1)])}
out['music.menu'] = {'sounds': music([('meridian', 2), ('menu_theme', 1)])}
json.dump(out, open(sys.argv[1], 'w'), indent=2)
print(len(out), 'events')
