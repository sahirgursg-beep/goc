# Vize ve Göç Verisi Takipçisi — Proje Dokümantasyonu

> AdSense Site #4 · Son güncelleme: 23 Kasım 2026
> Portföy: 5 sektör, 5 ayrı veri motoru. Bu site **göç ve vize** alanında, kendi veri motoruyla çalışır ve diğer sitelerle kod veya veritabanı paylaşmaz.

## Özet

ABD, İngiltere ve Kanada'ya çalışmak veya yerleşmek için başvuranlara hizmet eden İngilizce bir veri sitesi. Resmi kurumların yayınladığı bekleme sürelerini, vize bülteni tarihlerini, çekiliş sonuçlarını ve sponsor işveren listelerini takip eder. Hepsini **geçmişiyle birlikte** ve anlaşılır biçimde gösterir.

**Hedef:** 12–18 ayda aylık 1.000 $'ın üzerinde AdSense geliri. Portföyde hacmi en büyük site bu.

**Bu bir hukuki danışmanlık sitesi değildir.** Kişiye özel tavsiye vermez; resmi verileri derler, karşılaştırır ve tarihçesini tutar.

**Neden kazanır:**
- **Hacim:** `uscis processing times` ve `visa bulletin` ABD'de ayda 100.000–1 milyon arama alıyor. `crs calculator` İngiltere, Kanada ve Avustralya'da ayda 100.000–1 milyon arama alıyor.
- **Reklam değeri:** `perm processing time` tıklama başına 7–52 $. İngiltere'deki `skilled worker visa salary threshold` 9–62 $.
- **Geri dönen ziyaretçi:** Kullanıcı başvurusu sonuçlanana kadar (aylar, yıllar) her ay geri gelir. Vize bülteni her ay, Kanada çekilişleri yaklaşık iki haftada bir yayınlanır.
- **Sürekli değişen kurallar:** 2025–26'da H-1B kurası ücrete göre ağırlıklı sisteme geçti, bazı başvurulara 100.000 $ ücret geldi. Her değişiklik yeni arama dalgası demek.
- **Nijerya bağlantısı:** Nijeryalılar İngiltere ve Kanada göçünün büyük kitlelerinden. Sahibin bu kitleyi tanıması içerik avantajı. Hacmi Nijerya, Hindistan gibi ülkelerden gelen trafik büyütür; reklam gelirini ABD, İngiltere ve Kanada'daki ziyaretçiler taşır.

**Çalışma modeli:**
- Teknik altyapıyı ve veri hatlarını Claude kurar.
- Rehberleri yazar ekibi üretir.
- Sahip haftada 4–10 saat yön ve kalite kontrolü yapar.

**Çalışma adı:** Henüz belirlenmedi (bkz. Açık kararlar).

## Talep verisi (Keyword Planner, Kasım 2025 – Ekim 2026)

Arama sayıları Google'ın aralıklarıdır (B = bin, Mn = milyon). Tıklama ücreti "sayfanın üstü teklifi" düşük–yüksek aralığıdır.

**ABD (plan 1446841039)**

| Kelime | Aylık arama | Tıklama ücreti | Trend |
| --- | --- | --- | --- |
| uscis processing times | 100B–1Mn | 1,82–17,80 $ | Yıllık +%900 |
| visa bulletin | 100B–1Mn | 1,61–5,59 $ | Sabit |
| perm processing time | 10B–100B | 7,34–51,79 $ | Sabit |
| h1b lottery | 1B–10B | 4,23–65,02 $ | Sabit |
| h1b salary database | 1B–10B | 4,70–11,84 $ | Sabit |
| green card processing time | 1B–10B | 1,09–12,71 $ | Sabit |
| uscis fees | 1B–10B | 2,00–3,44 $ | Sabit |

**İngiltere + Kanada + Avustralya (plan 1446645080)**

| Kelime | Aylık arama | Tıklama ücreti | Trend |
| --- | --- | --- | --- |
| crs calculator | 100B–1Mn | 1,16–6,25 $ | Sabit |
| express entry draws | 10B–100B | 0,92–2,38 $ | Sabit |
| skillselect | 10B–100B | 1,00–2,98 $ | Sabit |
| skilled worker visa salary threshold | 1B–10B | 8,52–62,43 $ | Yıllık −%90 işareti |
| sponsor licence list | 1B–10B | 6,66–44,59 $ | Sabit |
| australia visa processing times | 1B–10B | 1,02–9,13 $ | Sabit |
| canada visa processing times | 1B–10B | 1,27–3,83 $ | Yıllık −%90 işareti |
| uk visa processing times | 100–1B | 0,92–2,20 $ | Yıllık −%90 işareti |

## Rakipler ve farkımız

| Alan | Mevcut oyuncular | Durum | Bizim farkımız |
| --- | --- | --- | --- |
| H-1B maaş ve sponsor veritabanı | h1bdata.info, MyVisaJobs, H1BGrader, Levels.fyi | **Kalabalık** | Faz 2'ye ertelendi. Giriş noktası değil, destek modülü |
| USCIS bekleme süreleri | USCIS'in kendi aracı + hukuk bürolarının sayfaları + vaka takip uygulamaları | Orta | USCIS yalnızca güncel süreyi gösteriyor. Biz aylık anlık görüntü saklayıp **trend** (hızlanıyor mu, yavaşlıyor mu) ve "başvurum normal süreyi aştı mı?" hesaplayıcısı sunarız |
| Vize bülteni | Hukuk büroları, forumlar | Orta | Kategori × ülke bazında çok yıllık hareket grafikleri, "tarihim ne zaman güncel olur?" tahmini (açıkça tahmin etiketiyle) |
| İngiltere sponsor listesi | GOV.UK CSV + birkaç arama sitesi | Orta | Günlük fark: "bu hafta eklenen / düşürülen / iptal edilen sponsorlar", şehir × vize yolu × derece filtreleri |
| Kanada Express Entry | Göç danışmanlarının siteleri | Orta-yüksek | Kategori bazında puan geçmişi, çekiliş takvimi ve puan hesaplayıcıyla bağlantılı tablolar |

**Sonuç:** Giriş noktamız, resmi kurumların yalnızca "bugünü" gösterdiği verilerin **geçmişi, trendi ve farkı**.

## Hedef kitle

- **ABD'de bekleyen başvuru sahibi:** Green card, vatandaşlık, çalışma izni veya H-1B başvurusu bekliyor; süreyi ve vize bülteni tarihini takip ediyor.
- **İngiltere'de iş arayan yabancı:** Nijerya, Hindistan, Filipinler gibi ülkelerden; sponsor işveren ve maaş eşiği arıyor (sağlık sektörü dahil).
- **Kanada'ya göç etmek isteyen:** Express Entry puanını ve çekilişleri takip ediyor.
- **İK uzmanı ve küçük işveren:** Sponsor durumu, maaş eşikleri, PERM süreleri.
- **Göç avukatları ve danışmanlar:** Hızlı veri kontrolü (ikincil kitle).

## Ürün kapsamı: araçlar

| Araç | Ne yapar | Faz |
| --- | --- | --- |
| USCIS bekleme süresi takipçisi | Form × ofis → güncel süre, son 12+ ayın trend grafiği, değişim yüzdesi | MVP |
| "Başvurum geç mi kaldı?" hesaplayıcı | Form + ofis + başvuru tarihi → resmi süreye göre durum ve sorgu açılabilecek tarih | MVP |
| Vize bülteni takipçisi | Kategori × doğum ülkesi → güncel tarih, yıllık hareket, geçmiş tablosu; yeni bülten çıkınca güncellenir | MVP |
| İngiltere sponsor listesi gezgini | İşveren adı, şehir, vize yolu, derece ile arama; günlük eklenen ve çıkarılan sponsorlar | MVP |
| Kanada Express Entry çekiliş takipçisi | Tüm çekilişler, kategori bazında asgari puan ve davet sayısı geçmişi | MVP |
| Kanada CRS puan hesaplayıcı | Resmi puan tablosuna göre tahmini puan; son çekilişlerle karşılaştırma | MVP |
| PERM bekleme süreleri | Çalışma Bakanlığı'nın yayınladığı aylık işleme tarihleri ve trend | Faz 2 |
| İngiltere Skilled Worker maaş eşikleri | Meslek kodu bazında asgari maaş ve "going rate" tablosu | Faz 2 |
| H-1B / PERM işveren verisi | İşveren bazında başvuru sayıları ve maaş aralıkları (Çalışma Bakanlığı açıklama dosyaları) | Faz 2 |
| Avustralya SkillSelect davet turları | Meslek bazında davet ve puan geçmişi | Faz 3 |
| Değişiklik uyarıları | Kullanıcı form/kategori seçer → süre veya bülten değişince e-posta | Faz 2 |

**Her araçta zorunlu olanlar**

- "Genel bilgidir, hukuki tavsiye değildir" uyarısı ve resmi kaynağa doğrudan bağlantı.
- Verinin yayın tarihi ve sitemizdeki son güncelleme zamanı.
- Tahminler (ör. bülten hareketi) açıkça "tahmin" etiketiyle ve yöntem açıklamasıyla gösterilir.
- Paylaşılabilir, indekslenebilir sonuç URL'si.

## Veri kaynakları ve güncelleme

| Kaynak | Kapsam | Erişim | Maliyet | Durum |
| --- | --- | --- | --- | --- |
| USCIS Case Processing Times | Form × ofis bazında bekleme süreleri | Resmi web aracı; arka uç veri formatı doğrulanacak | Ücretsiz | Kullanılabilir; aylık anlık görüntü alınacak |
| ABD Dışişleri Bakanlığı Visa Bulletin | Aile ve iş bazlı kategoriler, ülke bazında tarihler | Aylık web sayfası | Ücretsiz | Kullanılabilir; ayrıştırıcı yazılacak, geçmiş bültenler arşivden alınacak |
| Çalışma Bakanlığı OFLC açıklama dosyaları | LCA (H-1B), PERM, prevailing wage başvuruları; işveren, bölge, iş detayı | Üç aylık Excel/CSV | Ücretsiz | Kullanılabilir (Faz 2) |
| Çalışma Bakanlığı FLAG işleme tarihleri | PERM ve prevailing wage işleme süreleri | Web | Ücretsiz | Faz 2 |
| İngiltere Register of Licensed Sponsors | Lisanslı işverenler, şehir, vize yolu, derece | Her iş günü güncellenen CSV | Ücretsiz | Kullanılabilir |
| İngiltere Skilled Worker meslek kodları ve maaş eşikleri | Meslek bazında eşikler | GOV.UK yayınları | Ücretsiz | Faz 2 |
| Kanada IRCC Express Entry turları | Çekiliş tarihi, türü, davet sayısı, asgari puan | Resmi sayfa + JSON veri dosyası; IRCC açık veri | Ücretsiz | Kullanılabilir |
| Avustralya SkillSelect | Davet turları | Resmi sayfa | Ücretsiz | Faz 3 |

**Güncelleme stratejisi**

1. **Günlük:** İngiltere sponsor CSV'si indirilir, önceki günle karşılaştırılır. Eklenen, çıkarılan ve derecesi değişen işverenler kaydedilir.
2. **Günlük kontrol:** Kanada çekiliş verisi; yeni çekiliş olunca dakikalar içinde sayfa ve bülten güncellenir.
3. **Aylık:** USCIS bekleme süreleri anlık görüntüsü; vize bülteni yayınlanınca ayrıştırılır.
4. **Üç aylık:** Çalışma Bakanlığı açıklama dosyaları (Faz 2).
5. **Değişiklik kaydı:** Her değişiklik zaman damgasıyla saklanır. Trend grafikleri ve "bu ay ne değişti" sayfaları bu kayıttan üretilir.

## Teknik mimari ve araçlar

| Katman | Araç | Neden | Tahmini aylık maliyet |
| --- | --- | --- | --- |
| Web çatısı | Astro | Statik üretim, hızlı sayfalar | 0 $ |
| Barındırma ve CDN | Cloudflare Pages + Workers | Statik sayfalar, hesaplayıcılar, arama API'si | 0–5 $ |
| Veritabanı | PostgreSQL (Supabase veya Neon) | Zaman serileri, sponsor listesi, değişiklik kaydı | 0–25 $ |
| Veri hatları | Python + GitHub Actions | Günlük, aylık, üç aylık işler | 0 $ |
| Site içi arama | Typesense | 120.000+ sponsor işveren içinde hızlı arama | 0–15 $ |
| Grafikler | Hafif istemci tarafı grafik kütüphanesi | Trend ve bülten hareket grafikleri | 0 $ |
| E-posta | Resend | Süre ve bülten değişikliği uyarıları | 0–20 $ |
| Ölçüm | Search Console, GA4 | Trafik, ülke dağılımı, RPM | 0 $ |
| Reklam ve onay | AdSense + Google sertifikalı CMP | İngiltere/AB ziyaretçileri için onay zorunlu | 0 $ |

```mermaid
flowchart LR
    A["USCIS<br/>bekleme süreleri"] --> E
    B["Dışişleri<br/>Visa Bulletin"] --> E
    C["İngiltere<br/>sponsor CSV (günlük)"] --> E
    F["Kanada IRCC<br/>Express Entry turları"] --> E
    G["Çalışma Bakanlığı<br/>OFLC dosyaları (Faz 2)"] --> E
    E["Veri hattı<br/>GitHub Actions, Python<br/>anlık görüntü + fark kaydı"] --> D[("PostgreSQL<br/>zaman serileri,<br/>sponsorlar, değişiklikler")]
    D --> S["Statik sayfalar<br/>Astro → Cloudflare"]
    D --> P["Hesaplayıcılar ve arama<br/>Workers + Typesense"]
    D --> N["Uyarı bülteni<br/>Resend"]
```

**URL yapısı**

- `/us/processing-times/i-485/national-benefits-center`: form × ofis süre ve trend
- `/us/visa-bulletin/eb-2/india`: kategori × ülke bülten geçmişi
- `/us/visa-bulletin/2027-01`: aylık bülten özeti ve değişiklikler
- `/uk/sponsors/london/skilled-worker`: şehir × vize yolu sponsor listesi
- `/uk/sponsors/new/2026-w48`: bu hafta eklenen sponsorlar
- `/uk/sponsors/company/[şirket-adı]`: işveren sponsor sayfası
- `/canada/express-entry/draws`, `/canada/express-entry/draws/healthcare`
- `/canada/crs-calculator`, `/us/case-delay-calculator`
- `/guides/how-to-read-the-visa-bulletin`: rehberler

## SEO, içerik ve yazar ekibi

| Sayfa tipi | Kaynağı | Hedef adet (12. ay) | Örnek arama |
| --- | --- | --- | --- |
| USCIS form × ofis sayfaları | Veri | ~300 (aktif kombinasyonlar) | "i-485 processing time national benefits center" |
| Vize bülteni kategori × ülke sayfaları | Veri | ~50 | "eb2 india visa bulletin" |
| Aylık bülten ve süre özetleri | Veri + yazar özeti | Ayda 2–3 | "visa bulletin january 2027" |
| İngiltere sponsor şehir × yol sayfaları | Veri | ~500 (aşamalı) | "visa sponsorship companies in manchester" |
| Haftalık yeni sponsor sayfaları | Veri | Haftada 1 | "new uk visa sponsors" |
| Kanada çekiliş ve kategori sayfaları | Veri | Çekiliş başına 1 + kategori sayfaları | "latest express entry draw healthcare" |
| Rehberler | Yazar | 60 | "how to check uk sponsor licence", "what is priority date" |

**Kalite kuralları**

- Her veri sayfasında kaynak bağlantısı, yayın tarihi ve son güncelleme.
- İşveren sayfaları yalnızca resmi listede yer alan bilgiyi gösterir. İşveren hakkında yorum veya "işe alıyor" iddiası yapılmaz.
- Kişisel veri yayınlanmaz. Sitede bireysel başvuru sahibi bilgisi yok; kullanıcıların girdiği başvuru tarihleri tarayıcıda işlenir.
- Sponsor işveren sayfaları aşamalı açılır. Önce büyük şehirler ve sağlık, BT gibi çok aranan sektörler indekslenir; içerik açısından zayıf kalanlar `noindex` kalır.

**Yazar ekibi**

| Rol | Kişi | Haftalık çıktı | Not |
| --- | --- | --- | --- |
| Göç yazarı (İngilizce) | 1–2 | 2–3 rehber | Göç süreçlerini bizzat yaşamış veya göç bürosunda çalışmış olması tercih edilir |
| Uzman editör (göç avukatı veya lisanslı danışman, yarı zamanlı) | 1 | Rehberlerin teknik kontrolü | ABD ve İngiltere için ayrı uzman gerekebilir. Yazar sayfasında unvanı görünür |
| Sahip | Sen | Haftada 4–10 saat | Konu seçimi, Nijerya ve Afrika kitlesine yönelik içerik fikirleri |

## Gelir modeli ve 1K $ matematiği

Trafik karışık olacak: ABD, İngiltere ve Kanada içinden yüksek değerli, yurtdışından (Nijerya, Hindistan vb.) düşük değerli ziyaretçiler.

| Senaryo | Trafik karışımı | Tahmini RPM | Aylık görüntüleme (1K $ için) |
| --- | --- | --- | --- |
| Kötü | %40 ABD/İng./Kan., %60 diğer | ~4 $ | ~250.000 |
| Beklenen | %60 ABD/İng./Kan. | ~8 $ | ~125.000 |
| İyi | %75+ ABD/İng./Kan., PERM ve İngiltere maaş eşiği sayfaları güçlü | ~14 $ | ~71.000 |

RPM tahmindir; ilk 3 ayın AdSense verisiyle güncellenecek. Bu sitenin avantajı hacim ve geri dönen ziyaretçi: aylık 125.000 görüntüleme, bu nişteki arama hacmine göre ulaşılabilir bir hedef.

**Gelir kalemleri**

1. **AdSense (ana gelir).**
2. **İsteğe bağlı, Faz 3:** Göç avukatı veya danışman yönlendirme ortaklıkları. Yalnızca lisanslı ve doğrulanmış ortaklarla, açık beyanla.

## Uyum, hukuk ve AdSense politikaları

- **Hukuki tavsiye yok:** Site genel bilgi ve resmi veri sunar. ABD'de avukat olmayanların kişiye özel göç tavsiyesi vermesi yasak. İngiltere'de göç tavsiyesi OISC düzenlemesine tabi. Bu yüzden "senin durumunda şunu yap" türü kişisel yönlendirme yapılmaz; araçlar yalnızca resmi kurallara göre hesap yapar.
- **Resmi kurum izlenimi verilmez:** Tasarım, isim ve metinler devlet sitesi izlenimi vermez. Her sayfada "resmi kurum değildir" notu bulunur. Başvuru ücreti veya form doldurma hizmeti satılmaz.
- **Dolandırıcılığa karşı:** "Garantili vize", "sponsor bulma ücreti" gibi vaatlere karşı uyarı rehberi. Bu tür reklamverenler AdSense hesabından engellenir.
- **Kişisel veri:** Kullanıcının girdiği başvuru tarihleri ve numaralar sunucuya kaydedilmez. E-posta uyarısı için yalnızca e-posta ve seçilen kategori tutulur. GDPR (İngiltere/AB) ve Nijerya NDPA'ya uygun gizlilik politikası olur.
- **Kategori hassasiyeti:** Göç, Google'ın daha sıkı değerlendirdiği "para ve hayatınız" (YMYL) kategorisinde. Uzman editör, kaynak gösterme ve yazar sayfaları zorunlu.
- **AdSense başvurusu öncesi:** 25–30 rehber, çalışan MVP araçları, Hakkımızda, İletişim ve yazar sayfaları hazır olmalı.

## Yol haritası

| Faz | Dönem | Kapsam |
| --- | --- | --- |
| Faz 1 · MVP | Ay 0–2 | USCIS süre takipçisi + gecikme hesaplayıcı; vize bülteni takipçisi (geçmiş dahil); İngiltere sponsor gezgini + günlük fark; Kanada çekiliş takipçisi + CRS hesaplayıcı; 25–30 rehber |
| ◆ Kapı | Ay 2 sonu | **AdSense başvurusu** |
| Faz 2 · Büyüme | Ay 3–6 | PERM süreleri; İngiltere maaş eşikleri; H-1B/PERM işveren verisi; e-posta uyarıları; sponsor şehir sayfalarının genişlemesi |
| Faz 3 · Genişleme | Ay 7–12 | Avustralya SkillSelect; bülten hareket tahminleri; ortaklıklar |
| Faz 4 · Ölçek | Ay 12–18 | Yeni ülkeler (Almanya, İrlanda, Yeni Zelanda) Search Console verisine göre |
| ◆ Kapı | Ay 12–18 | **Hedef: 1K $+/ay** |

**KPI'lar:**
- indekslenen/yayınlanan sayfa oranı
- organik tıklama
- aylık görüntüleme ve **ülke dağılımı**
- RPM
- geri dönen ziyaretçi oranı
- uyarı abonesi sayısı
- veri gecikmesi (resmi yayından sitemize geçen süre)

## Riskler, açık kararlar ve sonraki adımlar

| Risk | Etki | Önlem |
| --- | --- | --- |
| Düşük RPM'li ülkelerden gelen trafik payı yüksek | Gelir hedefi gecikir | İçerik önceliği ABD/İngiltere/Kanada içindeki kullanıcılara; PERM, maaş eşiği gibi değerli kümeler |
| Resmi sitelerin biçim veya erişim değişikliği | Veri hattı bozulur | Değişiklik izleme, hata uyarısı, elle yedek akış |
| Kurallarda ani değişiklik (politika, mahkeme kararı) | Eski bilgi riski | Haber izleme, "son değişiklikler" sayfası, editör kontrolü |
| Hukuki tavsiye sınırının aşılması | Hukuki risk | Araçlar yalnızca resmi kuralı uygular; metinler uzman editör kontrolünden geçer |
| Hassas kategori nedeniyle AdSense veya Google değerlendirmesi | Onay ve sıralama gecikir | Uzman editör, şeffaf yöntem, kaynak ve tarih |
| H-1B veritabanı alanındaki güçlü rakipler | O kümede zor sıralama | Bu kümeyi Faz 2'de ve destek modülü olarak ele almak |

**Açık kararlar**

- [ ] Site adı ve alan adı (ülke tarafsız, "visa / immigration / tracker" içeren kısa bir .com)
- [ ] MVP'de hangi ülkeler (öneri: ABD + İngiltere + Kanada)
- [ ] Uzman editör: ABD ve İngiltere için ayrı mı, tek mi
- [ ] Yazar ekibi
- [ ] Veritabanı: Supabase mi Neon mu

**Sonraki adımlar**

- [ ] Sahip: açık kararları netleştir, yazar ekibini ve uzman editörü bul
- [ ] Claude: onaydan sonra repo iskeleti; İngiltere sponsor günlük fark hattı; Kanada çekiliş hattı; vize bülteni ayrıştırıcısı ve geçmiş arşivi; USCIS aylık anlık görüntü hattı
- [ ] İlk 30 rehber konusu listesi

## Kaynaklar

- [İngiltere Register of Licensed Sponsors: workers](https://www.gov.uk/csv-preview/6a27fac6f553ec11122217bf/2026-06-09_-_Worker_and_Temporary_Worker.csv)
- [Çalışma Bakanlığı OFLC performans ve açıklama verisi](https://www.dol.gov/agencies/eta/foreign-labor/performance)
- [Kanada Express Entry turları](https://www.canada.ca/en/immigration-refugees-citizenship/services/immigrate-canada/express-entry/submit-profile/rounds-invitations.html)
- [H-1B ağırlıklı kura ve 100.000 $ ücret (Morgan Lewis)](https://www.morganlewis.com/pubs/2025/12/year-end-immigration-alerts-h-1b-weighted-lottery-rule-issued-h-1b-fee-upheld-travel-ban-expanded)
