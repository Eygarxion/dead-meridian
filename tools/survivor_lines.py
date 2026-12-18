import json
import os
import re
import sys

SURVIVOR = {
    'mumble': [
        ('[sighs] Bir gün daha... Hâlâ hayattayım.', '[sighs] Another day... Still breathing.'),
        ('Annem olsa şimdi ne yapardı acaba...', 'I wonder what Mom would do right now...'),
        ('[whispering] Sessiz ol, sessiz ol... Duyarlar.', "[whispering] Quiet, quiet... They'll hear."),
        ('Sıcak bir duş için neler vermezdim.', "What I'd give for a hot shower."),
        ('Radyoda artık kimse konuşmuyor.', 'Nobody talks on the radio anymore.'),
        ('[humming softly] Hmm hmm hmm...', '[humming softly] Mm-hmm-hmm...'),
        ('Mermilerimi saymam lazım.', 'I should count my bullets.'),
        ('Uyumaya korkuyorum. Gözümü kapatınca onları görüyorum.', "I'm scared to sleep. I see them when I close my eyes."),
    ],
    'greet_stranger': [
        ('Fazla yaklaşma. Ne istiyorsun?', 'Stay back. What do you want?'),
        ('Silahını indir, öyle konuşalım.', "Lower your weapon and we'll talk."),
    ],
    'greet_friend': [
        ('Ah, sensin. Hâlâ hayattasın demek.', "Oh, it's you. Still alive, huh?"),
        ('Selam. Dışarısı bugün sakin mi?', 'Hey. Is it quiet out there today?'),
    ],
    'greet_close': [
        ('[happy] Sonunda geldin! Merak ettim seni.', '[happy] There you are! I was worried about you.'),
        ('Seni görünce içim rahatlıyor.', 'Seeing you makes me feel safe.'),
    ],
    'chat_stranger': [
        ('Burada uzun kalmayacağım. Kimseye güvenmem.', "I won't stay long. I don't trust anyone."),
        ('Bu şehirde kimse kalmadı... sanırım.', "There's no one left in this town... I think."),
        ('Ne kadar az konuşursak o kadar iyi.', 'The less we talk, the better.'),
        ('Yiyeceğin varsa sakla. Burada herkes aç.', 'If you have food, keep it hidden. Everyone out here is hungry.'),
    ],
    'chat_friend': [
        ('Eskiden kütüphanede çalışırdım. Şimdi kitap yerine mermi sayıyorum.', 'I used to work at a library. Now I count bullets instead of books.'),
        ('Dün gece köprünün oradan silah sesleri geldi. Uzak dur oradan.', 'Heard gunshots by the bridge last night. Stay away from there.'),
        ('Bazen dünyanın eskisi gibi olacağını hayal ediyorum.', 'Sometimes I dream the world goes back to normal.'),
        ('Haydutlar ölülerden de beter. En azından ölüler yalan söylemez.', "Bandits are worse than the dead. At least the dead don't lie."),
        ('Geçen hafta bir köpek buldum. Sonra o da gitti. Herkes gidiyor.', 'I found a dog last week. Then it left too. Everyone leaves.'),
        ('Gece yağmur yağınca onların ayak seslerini duyamıyorum. En kötüsü de bu.', "When it rains at night I can't hear their footsteps. That's the worst part."),
    ],
    'chat_close': [
        ('Sana bir şey itiraf edeyim mi? Seninleyken korkmuyorum.', "Can I tell you something? I'm not scared when I'm with you."),
        ('Bu iş bitince... deniz kenarında bir ev. Ne dersin?', 'When this is over... a little house by the sea. What do you say?'),
        ('[laughs softly] İlk tanıştığımızda az kalsın seni vuruyordum, biliyor musun?', '[laughs softly] I almost shot you when we first met, you know?'),
        ('Bazen sadece yanımda oturman yetiyor. Konuşmasak da olur.', "Sometimes it's enough that you just sit with me. We don't even have to talk."),
    ],
    'chat_busy': [
        ('Az önce konuştuk ya. Biraz nefes alayım.', 'We just talked. Let me catch my breath.'),
    ],
    'flirt_reject': [
        ('Hey! Yavaş ol bakalım. Seni tanımıyorum bile.', "Whoa, slow down. I don't even know you."),
        ('Ciddi misin? Dünyanın sonu geldi, sen bunu mu düşünüyorsun?', "Seriously? The world ended and that's what's on your mind?"),
    ],
    'flirt_shy': [
        ('[nervous laugh] Şu an değil... ama belki.', '[nervous laugh] Not now... but maybe.'),
        ('Beni utandırıyorsun.', "You're making me blush."),
    ],
    'flirt_yes': [
        ('[giggles] Sen de fena sayılmazsın.', "[giggles] You're not so bad yourself."),
        ('Bunu duymak... güzeldi. Teşekkür ederim.', 'That was... nice to hear. Thank you.'),
        ('Sana bakınca dünyanın sonunu unutuyorum.', 'When I look at you, I forget the world ended.'),
    ],
    'gift_bad': [
        ('Bu ne? Çürümüş... Şaka mı yapıyorsun?', "What is this? It's rotten... Are you kidding me?"),
        ('Bunu çöpe bile atmam.', "I wouldn't even throw this away."),
    ],
    'gift_meh': [
        ('Hmm... Sağ ol, sanırım.', 'Hmm... Thanks, I guess.'),
        ('Bununla ne yapacağımı bilmiyorum ama teşekkürler.', 'Not sure what to do with this, but thanks.'),
    ],
    'gift_good': [
        ('Oh, bu işime yarar. Teşekkür ederim!', "Oh, this'll come in handy. Thank you!"),
        ('Ne kadar düşüncelisin.', "That's really thoughtful of you."),
    ],
    'gift_great': [
        ('[gasps] Bunu nereden buldun? Harikasın!', '[gasps] Where did you find this? You are amazing!'),
        ('Bu... bu hayatımı kurtarabilir. Sağ ol.', 'This... this could save my life. Thank you.'),
    ],
    'gift_weapon': [
        ('Bir silah mı? [relieved] Artık kendimi koruyabilirim.', 'A weapon? [relieved] Now I can protect myself.'),
        ('Bu dünyada bundan değerli hediye olmaz.', "There's no better gift in this world."),
    ],
    'gift_tired': [
        ('Bugün bana yeterince şey verdin. Biraz da kendine sakla.', "You've given me enough today. Keep some for yourself."),
    ],
    'follow_yes': [
        ('Tamam, seninleyim. Arkanı kolluyorum.', "Okay, I'm with you. I've got your back."),
        ('Önden git, ben hemen arkandayım.', "Lead the way, I'm right behind you."),
    ],
    'follow_no': [
        ('Seni daha yeni tanıdım. Seninle hiçbir yere gelmem.', "I just met you. I'm not going anywhere with you."),
    ],
    'stay': [
        ('Burada beklerim. Ama çabuk dön.', "I'll wait here. Don't take too long."),
    ],
    'wander': [
        ('Peki. Ben buralarda olurum.', "Alright. I'll be around."),
    ],
    'inventory_no': [
        ('Eşyalarıma dokunmana izin vermem. Daha değil.', "I'm not letting you touch my stuff. Not yet."),
    ],
    'zombie': [
        ('[shouting] Ölüler geliyor!', '[shouting] The dead are coming!'),
        ('[shouting] Dikkat et, arkanda!', '[shouting] Watch out, behind you!'),
    ],
    'bandits': [
        ('[shouting] Haydutlar! Siper al!', '[shouting] Bandits! Take cover!'),
    ],
    'pain': [
        ('[pained gasp] Ah!', '[pained gasp] Ah!'),
        ('[groans in pain] Ugh!', '[groans in pain] Ugh!'),
        ('[sharp cry] Aah!', '[sharp cry] Aah!'),
    ],
    'death': [
        ('[weak, dying] Hayır... Lütfen...', '[weak, dying] No... please...'),
    ],
    'bandage': [
        ('Kanıyorum... Bandajın var mı?', "I'm bleeding... Do you have a bandage?"),
    ],
    'heal': [
        ('[exhales] Bu idare eder.', "[exhales] That'll do."),
    ],
    'captive_help': [
        ('[screaming] Yardım edin! Biri yardım etsin!', '[screaming] Help! Somebody help me!'),
        ('[screaming] İmdat! Lütfen!', '[screaming] Help! Please!'),
        ('[desperate scream] Kimse yok mu?!', '[desperate scream] Is anyone out there?!'),
    ],
    'captive_plead': [
        ('[crying] Lütfen bırakın beni...', '[crying] Please, let me go...'),
        ('Size bir şey yapmadım!', "I didn't do anything to you!"),
        ('[sobbing] Ne isterseniz alın, yeter ki gidin.', '[sobbing] Take whatever you want, just leave.'),
        ('[crying] Lütfen... Lütfen...', '[crying] Please... please...'),
    ],
    'captive_resist': [
        ('[angry] Çek ellerini üstümden!', '[angry] Get your hands off me!'),
        ('[shouting] Dokunma bana!', "[shouting] Don't touch me!"),
        ('[struggling] Bırak! Bırak dedim!', '[struggling] Let go! I said let go!'),
    ],
    'captive_rob': [
        ('Al, al hepsini! Başka bir şeyim yok!', "Take it, take everything! I've got nothing else!"),
    ],
    'captive_wounded': [
        ('[weak] Su... biraz su...', '[weak] Water... just some water...'),
        ('[pained] Kanamam durmuyor...', "[pained] The bleeding won't stop..."),
    ],
    'captive_beg': [
        ('[crying] Lütfen, yapma! Ailem var!', "[crying] Please, don't! I have a family!"),
        ('[terrified] Ne istersen yaparım, lütfen vurma!', "[terrified] I'll do anything, please don't shoot!"),
    ],
    'captive_wait': [
        ('Önce onları hallet! Hâlâ buradalar!', "Deal with them first! They're still here!"),
    ],
    'untie': [
        ('Lütfen, çöz beni! Çabuk!', 'Please, untie me! Hurry!'),
        ('Buradayım! Gitmeden beni çöz!', 'Over here! Untie me before you go!'),
    ],
    'thanks': [
        ('[crying with relief] Teşekkür ederim... Hayatımı kurtardın. Lütfen, bunu al.', '[crying with relief] Thank you... You saved my life. Please, take this.'),
        ('Sen olmasan ölmüştüm. Al, bu senin.', "I'd be dead without you. Here, this is yours."),
    ],
    'present': [
        ('Bak ne buldum. Senin için ayırdım.', 'Look what I found. I saved it for you.'),
    ],
    'hurt_by_player': [
        ('[shocked] Ne yapıyorsun?! Sana güvenmiştim!', '[shocked] What are you doing?! I trusted you!'),
    ],
    'trap': [
        ('[mocking laugh] Gerçekten inandın mı? Çocuklar, misafirimiz var!', "[mocking laugh] You really fell for it? Boys, we've got company!"),
    ],
    'propose_yes': [
        ('[emotional] Evet... Evet! Bu dünyada bile seninle bir hayat kurarım.', '[emotional] Yes... Yes! Even in this world, I want a life with you.'),
    ],
    'propose_no': [
        ('Bu çok güzel ama... Henüz hazır değilim.', "That's beautiful, but... I'm not ready yet."),
    ],
    'baby': [
        ('[softly] Bir bebek mi? Bu dünyada... Ama seninle olursa, evet.', '[softly] A baby? In this world... But with you, yes.'),
    ],
}

BANDIT = {
    'evt_taunt': [
        ('[laughs] Kaçacak yerin yok, tatlım.', '[laughs] Nowhere to run, sweetheart.'),
        ('Bak şuna, tir tir titriyor.', "Look at her, she's shaking."),
        ('Kimse seni duymuyor. Boşuna bağırma.', 'Nobody can hear you. Scream all you want.'),
        ('Şanslı günümüzdeyiz, çocuklar.', "It's our lucky day, boys."),
        ('Ağla bakalım, ağla.', 'Go on, cry.'),
    ],
    'evt_laugh': [
        ('[laughs heartily] Ha ha ha!', '[laughs heartily] Ha ha ha!'),
        ('[snickers] He he he...', '[snickers] Heh heh heh...'),
    ],
    'evt_harass': [
        ('Hadi ama, biraz kibar ol bize.', 'Come on, be nice to us.'),
        ('Bizimle geleceksin, istesen de istemesen de.', "You're coming with us, like it or not."),
        ('Ne o, korktun mu? [laughs]', 'What, scared? [laughs]'),
        ('Patron seni çok beğenecek.', "The boss is gonna like you."),
    ],
    'evt_rob': [
        ('Çantayı ver! Hemen!', 'Give me the bag! Now!'),
        ('Bu kadar mı? Başka ne saklıyorsun?', "That's it? What else are you hiding?"),
        ('Ellerini görebileceğim yerde tut.', 'Keep your hands where I can see them.'),
    ],
    'evt_sell': [
        ('Doğudaki kampa götürürüz, iyi para eder.', "We'll take her to the east camp. She'll fetch a good price."),
        ('Şimdilik bağlı kalsın. Sabah yola çıkarız.', 'Keep her tied up. We move at dawn.'),
        ('Patron memnun olacak.', 'The boss will be pleased.'),
    ],
    'evt_wound': [
        ('Bırak ölsün, zaten ısırılmıştır.', "Leave her. She's probably bitten anyway."),
        ('Mermiye yazık. Kendi kendine gider.', "Don't waste a bullet. She'll bleed out."),
        ('Çantasını al, gidelim.', "Grab her bag and let's go."),
    ],
    'evt_exec': [
        ('Son sözlerin var mı?', 'Any last words?'),
        ('Diz çök dedim!', 'I said on your knees!'),
        ('Erzağımızı çalanın sonu budur.', 'This is what happens when you steal from us.'),
        ('[cold] Saymaya başlıyorum. Üç... iki...', "[cold] I'm counting. Three... two..."),
    ],
    'evt_exec_fire': [
        ('[cold] Süre doldu.', "[cold] Time's up."),
    ],
    'evt_bait': [
        ('Bağırsın, ölüler gelsin.', 'Let her scream. The dead will come.'),
        ('Uzaktan izleriz. Bakalım ne olacak.', "We'll watch from here. Let's see what happens."),
        ('Yem işe yarıyor.', "The bait's working."),
    ],
    'evt_trap': [
        ('[laughs] Tuzağa düştün!', '[laughs] You walked right into it!'),
        ('Ne kadar safsın!', 'How naive can you be!'),
    ],
}

MALE = {
    'mumble': [
        ('[sighs] Bir gün daha atlattık.', '[sighs] Made it through another day.'),
        ('Jeneratör için yakıt bulmam lazım.', 'I need to find fuel for the generator.'),
        ('[whispering] Sakin ol... Sadece rüzgâr.', "[whispering] Easy... It's just the wind."),
        ('Eskiden sabahları koşuya çıkardım. Şimdi kaçıyorum.', 'I used to go jogging in the mornings. Now I just run.'),
        ('Konserve fasulye... yine.', 'Canned beans... again.'),
    ],
    'greet_stranger': [
        ('Orada dur. Kimsin sen?', 'Hold it right there. Who are you?'),
        ('Ellerini görebileceğim yerde tut.', 'Keep your hands where I can see them.'),
    ],
    'greet_friend': [
        ('Hey, tekrar görüşmek güzel.', 'Hey, good to see you again.'),
        ('Hâlâ ayaktasın, ha? Aferin.', 'Still standing, huh? Good.'),
    ],
    'greet_close': [
        ('[happy] İşte geldin! Seni bekliyordum.', '[happy] There you are! I was waiting for you.'),
        ('Seni görmek günümü güzelleştirdi.', 'Seeing you just made my day.'),
    ],
    'chat_stranger': [
        ('Burada herkes kendi başının çaresine bakar.', 'Out here, everyone looks out for themselves.'),
        ('Fazla soru sorma. Sağlığın için.', "Don't ask too many questions. For your own good."),
        ('Benden bir şey isteyeceksen, karşılığını getir.', "If you want something from me, bring something in return."),
    ],
    'chat_friend': [
        ('Eskiden tamirciydim. Şimdi silah tamir ediyorum.', 'I used to be a mechanic. Now I fix guns.'),
        ('Askerler burayı tutuyor ama ne kadar dayanırlar, bilmiyorum.', "The soldiers hold this place, but who knows how long they'll last."),
        ('Kuzeyde temiz su varmış diyorlar. Belki bir gün gideriz.', 'They say there is clean water up north. Maybe one day we go.'),
        ('Kardeşim bir yerlerde hayatta olmalı. Her gün radyoyu dinliyorum.', 'My brother has to be alive somewhere. I listen to the radio every day.'),
        ('Eskiden sabah koşusuna çıkardım. Şimdi her gün koşuyorum, ama başka sebepten.', 'I used to go jogging every morning. Now I run every day, just for other reasons.'),
    ],
    'chat_close': [
        ('Biliyor musun? Seninle olunca korkmuyorum.', "You know what? I'm not scared when I'm with you."),
        ('Bu iş bitince sana düzgün bir yemek ısmarlayacağım.', "When this is over, I'm buying you a proper dinner."),
        ('[laughs softly] Senin yanında uyuyabiliyorum. Uzun zamandır ilk defa.', "[laughs softly] I can actually sleep when you're around. First time in a long while."),
    ],
    'chat_busy': [
        ('Az önce konuştuk ya. Biraz nefes alayım.', 'We just talked. Let me catch my breath.'),
    ],
    'flirt_reject': [
        ('Yavaş ol. Daha seni tanımıyorum bile.', "Slow down. I don't even know you yet."),
        ('Ciddi misin? Şu an mı?', 'Seriously? Right now?'),
    ],
    'flirt_shy': [
        ('[nervous laugh] Beni hazırlıksız yakaladın.', '[nervous laugh] You caught me off guard.'),
        ('Şey... Belki. Bir gün.', 'Well... Maybe. Someday.'),
    ],
    'flirt_yes': [
        ('[chuckles] Sen de fena sayılmazsın.', "[chuckles] You're not so bad yourself."),
        ('Sana bakınca dünyanın sonunu unutuyorum.', 'When I look at you, I forget the world ended.'),
    ],
    'gift_bad': [
        ('Bu ne? Çürümüş... Şaka mı bu?', 'What is this? Rotten... Is this a joke?'),
    ],
    'gift_meh': [
        ('Hmm... Sağ ol, sanırım.', 'Hmm... Thanks, I guess.'),
    ],
    'gift_good': [
        ('Bu işime yarar. Teşekkürler!', "This'll come in handy. Thanks!"),
        ('Ne kadar düşüncelisin.', "That's really thoughtful of you."),
    ],
    'gift_great': [
        ('[surprised] Bunu nereden buldun? Harikasın!', '[surprised] Where did you find this? You are amazing!'),
    ],
    'gift_weapon': [
        ('Bir silah! İşte bu dünyada gerçek hediye budur.', "A weapon! Now that's a real gift in this world."),
    ],
    'gift_tired': [
        ('Bugün yeterince verdin. Biraz da kendine sakla.', "You've given me enough today. Keep some for yourself."),
    ],
    'follow_yes': [
        ('Tamam, seninleyim. Arkanı kollarım.', "Alright, I'm with you. I've got your back."),
        ('Önden git, hemen arkandayım.', "Lead the way, I'm right behind you."),
    ],
    'follow_no': [
        ('Seni daha yeni tanıdım. Hiçbir yere gelmiyorum.', "I just met you. I'm not going anywhere."),
    ],
    'stay': [
        ('Burada beklerim. Çabuk dön.', "I'll wait here. Don't be long."),
    ],
    'wander': [
        ('Peki. Ben buralarda olurum.', "Alright. I'll be around."),
    ],
    'inventory_no': [
        ('Eşyalarıma dokunma. Daha değil.', "Don't touch my stuff. Not yet."),
    ],
    'zombie': [
        ('[shouting] Ölüler geliyor!', '[shouting] The dead are coming!'),
        ('[shouting] Dikkat, arkanda!', '[shouting] Watch out, behind you!'),
    ],
    'bandits': [
        ('[shouting] Haydutlar! Siper al!', '[shouting] Bandits! Take cover!'),
    ],
    'pain': [
        ('[pained grunt] Agh!', '[pained grunt] Agh!'),
        ('[groans in pain] Ugh!', '[groans in pain] Ugh!'),
        ('[sharp cry] Aah!', '[sharp cry] Aah!'),
    ],
    'death': [
        ('[weak, dying] Buraya kadarmış...', "[weak, dying] So this is it..."),
    ],
    'bandage': [
        ('Kanıyorum... Bandajın var mı?', "I'm bleeding... Got a bandage?"),
    ],
    'heal': [
        ('[exhales] Bu idare eder.', "[exhales] That'll do."),
    ],
    'present': [
        ('Bak ne buldum. Senin için ayırdım.', 'Look what I found. I saved it for you.'),
    ],
    'hurt_by_player': [
        ('[shocked] Ne yapıyorsun?! Sana güvenmiştim!', '[shocked] What are you doing?! I trusted you!'),
    ],
    'propose_yes': [
        ('[emotional] Evet! Bin kere evet. Bu dünyada bile seninleyim.', "[emotional] Yes! A thousand times yes. Even in this world, I'm with you."),
    ],
    'propose_no': [
        ('Bu çok anlamlı ama... Henüz hazır değilim.', "That means a lot, but... I'm not ready yet."),
    ],
    'baby': [
        ('[softly] Bir çocuk mu? Bu dünyada... Ama seninle olursa, evet.', '[softly] A child? In this world... But with you, yes.'),
    ],
}

PLAYER = {
    'hear_help': ('Biri yardım istiyor... Oradan geliyor.', "Someone's calling for help... over there."),
    'rescued': ('Tamam, artık güvendesin.', "It's okay. You're safe now."),
    'bleeding': ('[pained grunt] Kanıyorum... Bunu sarmam lazım.', "[pained grunt] I'm bleeding... Gotta patch this up."),
    'infected': ('[coughing] Lanet olsun... Isırıldım.', "[coughing] Damn it... I've been bitten."),
    'cured': ('[relieved exhale] Ateşim düşüyor...', "[relieved exhale] The fever's breaking..."),
    'low_health': ('[heavy breathing] Fazla dayanamam...', "[heavy breathing] Can't take much more..."),
    'hungry': ('Midem kazınıyor... Bir şeyler yemeliyim.', 'My stomach is growling... I need to eat.'),
    'horde': ('Geliyorlar... Hazırlan.', "They're coming... Get ready."),
}

TAG = re.compile(r'\[[^\]]*\]\s*')


def survivor_keys(table=None):
    keys = []
    for cat, lines in (table or SURVIVOR).items():
        for i in range(len(lines)):
            keys.append((cat + str(i), lines[i]))
    return keys


def bandit_keys():
    keys = []
    for cat, lines in BANDIT.items():
        if len(lines) == 1:
            keys.append((cat, lines[0]))
        else:
            for i in range(len(lines)):
                keys.append((cat + str(i), lines[i]))
    return keys


def clean(text):
    return TAG.sub('', text).strip()


def script(keys, lang):
    idx = 0 if lang == 'tr' else 1
    return '\n\n'.join(pair[idx] for _, pair in keys)


if __name__ == '__main__':
    root = os.path.join(os.path.dirname(__file__), '..', 'res')
    cats = {cat: [cat + str(i) for i in range(len(lines))] for cat, lines in SURVIVOR.items()}
    male_cats = {cat: [cat + str(i) for i in range(len(lines))] for cat, lines in MALE.items()}
    durations = {}
    sound_dir = os.path.join(root, 'assets', 'deadmeridian', 'sounds', 'survivor')
    if os.path.isdir(sound_dir):
        import subprocess, math
        for lang in os.listdir(sound_dir):
            for v in os.listdir(os.path.join(sound_dir, lang)):
                for f in os.listdir(os.path.join(sound_dir, lang, v)):
                    p = os.path.join(sound_dir, lang, v, f)
                    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout or 2)
                    durations[f[:-4]] = max(durations.get(f[:-4], 0), math.ceil(d * 20) + 6)
    os.makedirs(os.path.join(root, 'data', 'deadmeridian', 'survivor'), exist_ok=True)
    json.dump({'categories': cats, 'male_categories': male_cats, 'duration': durations}, open(os.path.join(root, 'data', 'deadmeridian', 'survivor', 'lines.json'), 'w'), indent=1)
    for lang, idx in (('tr_tr', 0), ('en_us', 1)):
        path = os.path.join(root, 'assets', 'deadmeridian', 'lang', lang + '.json')
        data = json.load(open(path), object_pairs_hook=dict)
        for key, pair in survivor_keys():
            data['survivor.line.' + key] = clean(pair[idx])
        for key, pair in survivor_keys(MALE):
            data['survivor.male.' + key] = clean(pair[idx])
        for key, pair in bandit_keys():
            data['subtitles.deadmeridian.bandit.' + key] = clean(pair[idx])
        for key, pair in PLAYER.items():
            data['subtitles.deadmeridian.player.say.' + key] = clean(pair[idx])
        json.dump(data, open(path, 'w'), ensure_ascii=False, indent=2)
    print(len(survivor_keys()), 'survivor lines,', len(bandit_keys()), 'bandit lines,', len(PLAYER), 'player lines')
    print('survivor chars tr', len(script(survivor_keys(), 'tr')), 'en', len(script(survivor_keys(), 'en')))
    print('bandit chars tr', len(script(bandit_keys(), 'tr')), 'en', len(script(bandit_keys(), 'en')))
