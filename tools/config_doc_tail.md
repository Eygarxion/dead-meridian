## Zorluk profilleri

Öncelik: konu dosyasındaki değer × profil çarpanı. Profil hiçbir dosyayı yeniden yazmaz; Efe'nin özel değerleri korunur. `custom` seçilirse `[profile.custom]` çarpanları kullanılır.

| Çarpan | Kolay | Normal | Zor | Bağlandığı yer |
|---|---|---|---|---|
| Zombi/boss canı | 0.75 | 1.0 | 1.25 | `#deadmeridian:zombies` doğunca kalıcı modifier (`deadmeridian:profile`) |
| Zombi/boss hasarı | 0.75 | 1.0 | 1.25 | aynı |
| Nüfus yoğunluğu | 0.75 | 1.0 | 1.25 | `DayEscalation.density` |
| Loot kalma şansı | 1.25 | 1.0 | 0.8 | `ScarceLoot` tablo şansı |
| Enfeksiyon şansı | 0.67 | 1.0 | 1.33 | `InfectionEvents` |
| Baskın büyüklüğü | 0.75 | 1.0 | 1.25 | `RaidConfig.groupScale` |

Durum: Normal = tasarlanan deneyim, varsayılan. Kolay/Zor çarpanları öneri; Efe onayı bekliyor.

## Entegrasyon matrisi

| Mod | Ana moddaki kullanım | Kapatma anahtarı | Mod yokken / kapalıyken |
|---|---|---|---|
| TaCZ | Silah sesi, yetenek bonusları, NPC/zombi/başlangıç silahları, taret | `tacz_noise`, `tacz_skills`, `tacz_npc_guns` | Ses dinleyicisi kayıtlı değil; NPC'ler yakın dövüş; başlangıç kitinde silah yok |
| Simple Voice Chat | Konuşma zombi çeker | `voice_chat` | Plugin yüklenmez, etkisi yok |
| FTB Teams | Hikâye ilerlemesi takımla paylaşılır | `ftb_teams` | Yakındaki oyuncular grup sayılır |
| FTB Quests | Görev kitabı (datapack/quests klasörü) | Görev dosyasını silmek | Görev yok; oyun ilerler |
| Pufferfish's Skills | Yetenek ağacı (datapack) | Modu kaldırmak | Ağaç yok, öznitelikler varsayılan 1.0 |
| Sophisticated Backpacks | Aksesuar slotu | Modu kaldırmak | Slot kaydı yapılmaz |
| Better Combat | Ana mod koduyla bağlantı yok | — | Etkisiz |
| Iris / shader | Kod bağlantısı yok | — | Etkisiz |
| Hysteria | Kod bağlantısı yok | — | Etkisiz |
| Dead Meridian Arsenal | Ana moda bağımlı eklenti; tezgâhta geliştirmeler sekmesi (parkur 7 Ara'da kaldırıldı, yeniden tasarlanacak) | Eklentiyi kaldırmak | Tezgâhta geliştirme sekmesi gizlenir |
| Dead Meridian Buildings | Ana moda bağımlı yapı eklentisi; sıklık `deadmeridian-structures.toml` | Eklentiyi kaldırmak | Yapılar üretilmez |

## Sürüm matrisi

| Bileşen | Sürüm | Doğrulama |
|---|---|---|
| Minecraft | 1.21.1 | Efe'nin profili |
| NeoForge | 21.1.268 | Efe'nin profili |
| Java | 21 | Derleme |
| Pufferfish's Skills | 0.19.2 | Görev 18 testi |
| TaCZ | resmi NeoForge sürümü (profildeki) | Görev 15 sonrası testler |

## Doğrulanmamış yapılandırmalar

- Görünmez zırh: `HumanoidArmorLayerMixin` mod zırhlarını `entityCutoutNoCull` ile çiziyor. Doğrulanmamış kombinasyonlar: Iris shader açık + Hysteria açık, Iris shader açık + Hysteria kapalı, Iris shader kapalı + Hysteria açık, ShoulderSurfing kapalı. Yalnızca Efe'nin varsayılan profili (shader kapalı) gözle görüldü.
- Kolay ve Zor profilleri oyunda denenmedi.
- Her entegrasyon anahtarı tek tek kapatılarak test edilmedi.
