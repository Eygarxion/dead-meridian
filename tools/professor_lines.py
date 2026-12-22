import json
import os
import sys

BOSSES = ['meltdown', 'bulwark', 'abomination', 'drifter', 'runaway', 'brood_mother', 'subject_zero']

LINES = {
    'intro0': ('Sen de kimsin? Kapıdaki askerler seni nasıl içeri aldı? ... Dosyayı okudun demek. O zaman saçmalamayı bırak ve dinle.',
               'Who are you? How did the guards let you in? ... So you read the file. Then stop gawking and listen.'),
    'intro1': ('Meridyen virüsünü bu laboratuvarda biz geliştirdik. Silah olsun diye. Tedaviyi de ben bulacağım, çünkü bu karmaşayı başlatan ekibin başı bendim.',
               'We built the Meridian virus in labs like this one. As a weapon. And I will find the cure, because I led the team that started this mess.'),
    'intro2': ('Bana yedi örnek lazım. Yedi büyük mutasyon, yedi ayrı DNA. Onları öldür, örneklerini getir. Gerisini bana bırak.',
               'I need seven samples. Seven great mutations, seven different strands of DNA. Kill them, bring me their samples. Leave the rest to me.'),
    'talk0': ('Sohbet etmeye vaktim yok. Dünya yanıyor, fark etmedin mi?', 'I have no time for chit-chat. The world is burning, or did you not notice?'),
    'talk1': ('Laboratuvarımda dolaşıp durma. Bir şeye dokunursan seni kendim vururum.', 'Stop wandering around my lab. Touch anything and I will shoot you myself.'),
    'talk2': ('Hava durumu mu? Ciddi misin? Git bana DNA getir.', 'The weather? Are you serious? Go and bring me DNA.'),
    'talk3': ('Boş laf sevmem. İşine bak.', 'I do not like idle talk. Get back to work.'),
    'talk4': ('Kaç gündür uyumadığımı biliyor musun? Hayır, bilmiyorsun. Git.', 'Do you know how many days I have gone without sleep? No, you do not. Go.'),
    'talk5': ('Askerler seni içeri aldı diye arkadaş olduk sanma.', 'Do not think we are friends just because the soldiers let you in.'),
    'talk6': ('Kahve yok. Şeker yok. Sabır da yok. Ne istiyorsun?', 'No coffee. No sugar. No patience either. What do you want?'),
    'talk7': ('Gözlüğüm nerede... Ah, kafamdaymış. Sen hâlâ burada mısın?', 'Where are my glasses... Ah, on my head. Are you still here?'),
    'scold0': ('Elin bomboş. Bir de gelmiş teslim edeceğim diyorsun. Zamanımı çalma!', 'Your hands are empty. And you come here talking about a delivery. Do not waste my time!'),
    'scold1': ('DNA nerede? Cebinde mi saklıyorsun? Yok mu? O zaman git getir!', 'Where is the DNA? Hiding it in your pocket? No? Then go and get it!'),
    'scold2': ('Bana boş elle gelme dedim. Kulakların da mı enfekte oldu?', 'I told you not to come back empty-handed. Are your ears infected too?'),
    'scold3': ('Örnek yoksa konuşma da yok. Kapı arkanda.', 'No sample, no conversation. The door is behind you.'),
    'dup0': ('Bundan bende zaten var. İki tane ne yapayım, kolye mi takayım?', 'I already have this one. What would I do with two, wear one as a necklace?'),
    'done0': ('Serumu kullandın mı? Hâlâ ayakta olduğuna göre işe yaramış.', 'Did you use the serum? You are still standing, so it must have worked.'),
    'done1': ('Git, insanları bul. Bu serumu çoğaltmak için bana kan lazım, sağlıklı kan.', 'Go, find people. I need blood to multiply this serum, healthy blood.'),
    'meltdown0': ('Bu örnek... Erimiş. Reaktörde çalışan bir teknisyendi, radyasyon zehirlenmesiyle getirilmişti.',
                  'This sample... the Meltdown. He was a reactor technician, brought in with radiation poisoning.'),
    'meltdown1': ('Virüs radyasyonla birleşti. Hücreleri durmadan bölündü, kendi bedeni onu eritti ama ölmesine izin vermedi.',
                  'The virus fused with the radiation. His cells kept dividing, his own body melted him, yet it never let him die.'),
    'meltdown2': ('Bu DNA virüsün radyasyona nasıl tutunduğunu gösterecek. İyi iş. Ama sakın şımarma.',
                  'This DNA will show me how the virus clings to radiation. Good work. Do not let it go to your head.'),
    'bulwark0': ('Kalkanlı Dev. Çevik kuvvette polisti. Kemik hastalığı vardı, kemikleri kırılıp duruyordu.',
                 'The Bulwark. He was a riot officer. He had a bone disease, his bones kept breaking.'),
    'bulwark1': ('Virüs kemiklerini zırh gibi kalınlaştırdı. Kalkanını hâlâ bırakmamıştı, değil mi? Görev bilinci virüse bile direndi.',
                 'The virus thickened his bones like armor. He still held his shield, did he not? His sense of duty outlived even the virus.'),
    'bulwark2': ('Bu örnek virüsün kemik dokusunu nasıl yeniden yazdığını anlatıyor. Masaya bırak.',
                 'This sample tells me how the virus rewrites bone tissue. Put it on the table.'),
    'abomination0': ('Ucube... Tek bir denek değil bu. Yakma çukurunda cesetleri yakamadılar. Yakıt bitti, askerler kaçtı.',
                     'The Abomination... This is not one subject. At the burn pit they could not finish the bodies. The fuel ran out, the soldiers fled.'),
    'abomination1': ('Virüs ölüleri birbirine kaynattı. Bu örnekte en az on iki farklı insanın DNA\'sı var.',
                     'The virus welded the dead together. There are at least twelve different people in this sample.'),
    'abomination2': ('Midem bulandı ama işe yarayacak. Virüsün dokuları nasıl birleştirdiğini artık görebiliyorum.',
                     'It turns my stomach, but it will work. Now I can see how the virus joins tissue together.'),
    'drifter0': ('Avare. Panayırda çalışan bir adamdı, ağır uykusuzluk hastasıydı. Aylarca gözünü kırpmadan yaşamış.',
                 'The Drifter. He worked at the fairground and suffered from severe insomnia. Lived for months without closing his eyes.'),
    'drifter1': ('Virüs onu hiç uyumayan bir avcıya çevirdi. Çığlığı insanın beyin dalgalarını bozuyor.',
                 'The virus turned him into a hunter that never sleeps. His scream scrambles the waves of the brain.'),
    'drifter2': ('Bu örnek sinir sistemi için anahtar. Tedavi beyne ulaşamazsa hiçbir işe yaramaz.',
                 'This sample is the key to the nervous system. If the cure cannot reach the brain, it is worthless.'),
    'runaway0': ('Firari. Her şey aslında onunla başladı. Duvarlara tırmanıp karantinayı aşan ilk o oldu.',
                 'The Runaway. In truth, everything began with him. He was the first to climb the walls and break the quarantine.'),
    'runaway1': ('Kas hastalığı tedavisi gören bir sporcuydu. Virüs kaslarını aşırı güçlendirdi, tırnaklarını kancaya çevirdi.',
                 'He was an athlete being treated for a muscle disease. The virus overgrew his muscles and turned his nails into hooks.'),
    'runaway2': ('O duvarı aştığı gece dünya bitti. Bu örnek yayılmanın haritası gibi. Hepsi burada yazıyor.',
                 'The night he crossed that wall, the world ended. This sample is like a map of the spread. It is all written here.'),
    'brood_mother0': ('Kuluçka Ana. Rahim kanseri olan bir hastaydı. Son çare olarak deneye gönüllü oldu.',
                      'The Brood Mother. She was a patient with uterine cancer. She volunteered for the trial as a last resort.'),
    'brood_mother1': ('Tümörleri virüsle birlikte kuluçka keselerine dönüştü. Kuluçkahanede tek başına bir ordu doğuruyordu.',
                      'Her tumors became brood sacs together with the virus. In the Hatchery she was birthing an army on her own.'),
    'brood_mother2': ('Bu örnek virüsün kendini nasıl kopyaladığını gösteriyor. Zavallı kadın. Huzur bulmuş olmalı.',
                      'This sample shows how the virus copies itself. Poor woman. I hope she found peace.'),
    'subject_zero0': ('Denek Sıfır. Virüsü ilk taşıyan insan. O benim... benim hastamdı. Nadir bir kan hastalığı vardı.',
                      'Subject Zero. The first human to carry the virus. He was my... my patient. He had a rare blood disease.'),
    'subject_zero1': ('Onu Kara Saha\'da, yerin metrelerce altında tuttuk. Virüs onda mutasyona uğramadı, onunla anlaştı. Düşünebiliyordu.',
                      'We kept him at the Black Site, far beneath the ground. The virus did not mutate in him, it made a deal with him. He could think.'),
    'subject_zero2': ('Tedavinin anahtarı hep ondaydı ama ona kimse yaklaşamıyordu. Sen yaklaştın. Bunu unutmayacağım.',
                      'The key to the cure was always in him, but nobody could get close. You did. I will not forget that.'),
    'final0': ('Yedi örnek. Yedisi de burada. Otuz yıllık kariyerimde ilk kez ellerim titriyor.',
               'Seven samples. All seven of them, right here. For the first time in thirty years, my hands are shaking.'),
    'final1': ('Sana gerçeği anlatayım. Meridyen bir tedavi olarak başladı. Kanseri, kemik hastalıklarını, sinir hasarını onaracak bir virüs.',
               'Let me tell you the truth. Meridian began as a cure. A virus that would repair cancer, bone disease, nerve damage.'),
    'final2': ('Sonra devlet bir silah istedi. Biz de verdik. Denekler hastaydı, umutsuzdu. Hepsi imza attı.',
               'Then the state wanted a weapon. And we gave them one. The subjects were sick and desperate. Every one of them signed.'),
    'final3': ('Virüs her hastalıkla farklı birleşti. Mide kanseri olan denek asit kusmaya başladı. Obez olan şişti ve patladı, laboratuvarın duvarını yıktı.',
               'The virus merged differently with every disease. The one with stomach cancer began spitting acid. The obese one swelled and burst, and tore down the lab wall.'),
    'final4': ('Denekler kaçtı. Bölgeyi duvarlarla çevirdik, içerideki herkesi gözden çıkardık. Firari duvara tırmanana kadar.',
               'The subjects escaped. We walled the region off and wrote off everyone inside. Until the Runaway climbed the wall.'),
    'final5': ('İlk tedavimiz işe yaramadı çünkü tek bir virüse göre yapılmıştı. Oysa her mutasyon başka bir dil konuşuyordu.',
               'Our first cure failed because it was made for a single virus. But every mutation spoke a different language.'),
    'final6': ('Bu yedi DNA o dillerin sözlüğü. Şimdi hepsini birleştirebilirim. Buna Meridyen Serumu diyeceğim.',
               'These seven strands are the dictionary of those languages. Now I can combine them all. I will call it the Meridian Serum.'),
    'final7': ('Al bakalım. İlk doz senin. Seni ısırıkların enfeksiyonuna karşı bağışık yapacak. Ama mutasyona uğramışları geri getirmez.',
               'Here. The first dose is yours. It will make you immune to the infection from bites. But it will not bring back the ones who have turned.'),
    'final8': ('Şimdi git. Hayatta kalanları bul. Bu serumu çoğaltacağız ve bu sefer doğru olanı yapacağız. ... Teşekkür ederim.',
               'Now go. Find the survivors. We will multiply this serum, and this time we will do the right thing. ... Thank you.'),
}

DELIVERY = {b: [k for k in sorted(LINES) if k.startswith(b) and k[len(b):].isdigit()] for b in BOSSES}


def ticks(text):
    return int(len(text) / 14.5 * 20) + 24


def java(durations=None):
    keys = sorted(LINES)
    durations = durations or {k: max(ticks(LINES[k][0]), ticks(LINES[k][1])) for k in keys}
    rows = ',\n'.join('            Map.entry("%s", %d)' % (k, durations[k]) for k in keys)
    return '''package com.eygarxion.deadmeridian.entity;

import java.util.Map;

public final class ProfessorLines {
    public static final Map<String, Integer> DURATION = Map.ofEntries(
%s);

    private ProfessorLines() {
    }

    public static int duration(String key) {
        return DURATION.getOrDefault(key, 80);
    }
}
''' % rows


if __name__ == '__main__':
    root = os.path.join(os.path.dirname(__file__), '..')
    for lang, idx in (('tr_tr', 0), ('en_us', 1)):
        p = os.path.join(root, 'res/assets/deadmeridian/lang/%s.json' % lang)
        d = json.load(open(p, encoding='utf-8'))
        for k, v in LINES.items():
            d['professor.deadmeridian.' + k] = v[idx]
        json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    if len(sys.argv) > 1 and sys.argv[1] == 'durations':
        import subprocess
        durs = {}
        for k in LINES:
            best = 0
            for lang in ('tr', 'en'):
                f = os.path.join(root, 'res/assets/deadmeridian/sounds/professor/%s/%s.ogg' % (lang, k))
                if os.path.exists(f):
                    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout
                    best = max(best, float(out.strip() or 0))
            durs[k] = int(best * 20) + 16 if best else max(ticks(LINES[k][0]), ticks(LINES[k][1]))
        src = java(durs)
        open(os.path.join(root, 'src/com/eygarxion/deadmeridian/entity/ProfessorLines.java'), 'w').write(src)
    else:
        open(os.path.join(root, 'src/com/eygarxion/deadmeridian/entity/ProfessorLines.java'), 'w').write(java())
    print(len(LINES), 'lines', sum(len(v[0]) + len(v[1]) for v in LINES.values()), 'chars')
