# Gizem Fabrikası
Türkçe, dikey (1080×1920, 30 fps, ~60 sn) 3D animasyonlu gizem videolarını uçtan uca kodla üretir. Hazır görsel, stok video ya da ses örneği kullanılmaz.

## Komutlar
```bash
./kur.sh                                       # bir kez: paketler + ses modelleri (modeller/ git'e girmez)
python3 uret.py bolumler/dyatlov.json          # tek bölüm
python3 uret.py --siradaki [--adet 3]          # konular.json'daki sıradaki konu
python3 uret.py <bölüm> --ses                  # yalnız seslendirme + miks (~1-2 dk)
python3 uret.py <bölüm> --kareler 1.5,20,45    # yalnız önizleme kareleri → cikti/<id>/kareler
python3 uret.py <bölüm> --taslak               # düşük çözünürlüklü hızlı render
```
Çıktı `cikti/<id>/`: `<id>.mp4`, `kapak.jpg`, `altyazi.srt`, `paylasim.txt` (başlık, açıklama, etiket, kaynak).
4 çekirdekli, GPU'suz makinede 60 sn'lik video ~7-8 dk'da render olur. GPU'lu makinede `GIZEM_GPU=1` denenebilir (test edilmedi). Yarıda kesilen render aynı komutla kaldığı parçadan sürer.

## Nasıl çalışır
1. **Senaryo** (`gizem/senarist.py`): bölüm JSON'u yoksa Claude API web araştırmasıyla yazar; `dogrula()` hataları render'dan önce yakalayıp modele geri verir (en çok 4 deneme). Bekleyen konu 3'ün altına inince yeni konu önerir.
2. **Seslendirme** (`gizem/gemini_ses.py`): Gemini 3.8 Flash TTS, varsayılan ses `Umbriel`, bölüm JSON'undaki `ses` alanı bunu ezer. Ayarlar `ayarlar.json`; sahne tonu bölüm JSON'undaki `ton` alanından gelir ve `speechMetadata.style` içine yazılır (metne yazılırsa sesli okunur). Gemini kelime zamanı vermez: aynı metin yerelde Piper ile üretilir (`seslendirme.py`, zamanları bilinir) ve DTW ile Gemini kaydına eşlenir.
3. **Kurgu** (`gizem/kurgu.py`): JSON'daki `"kelime"` bağlarını saniyeye çevirir → `cikti/<id>/zaman.json`; görüntüdeki her olaya sesini ekler (`olaylar()`), müzik/ortam/efekti konuşmanın altına çekip −14 LUFS'a miksler.
4. **Ses sentezi** (`gizem/sentez.py`): bütün efektler, ortam sesleri ve müzik numpy ile sentezlenir.
5. **Görüntü** (`motor/`): `isle.mjs` başsız Chromium'da Three.js ile kareleri paralel işler. Her kare yalnız zamana bağlıdır; `Math.random`/`Date` KULLANMA, `tohum()` kullan, yoksa işçiler arasında görüntü sıçrar.

## Seslendirme kuralı (kullanıcı talimatı)
- Her bölüm sahne sahne DEĞİL, **tek Gemini isteğiyle** seslendirilir (istekte sahne başına bir parça vardır, her parçanın kendi tonu olur).
- Kayıtlar `kayitlar/` içinde saklanır ve git'e girer. **Aynı metin tekrar üretilmez**: aynı metin + ses için, ton değişse bile, kayıtlı dosya kullanılır. Yeniden okutmak ancak kullanıcı isterse, ilgili `.flac` silinerek yapılır.
- Ücretsiz kota modelde günde 10 istek; otomatik yeniden deneme bu yüzden kapalı. Metni kesinleştirmeden (`dogrula()` → `[]`) seslendirme alma. `ses_dene.py` her ses için bir istek harcar.
- Tam bölüm isteği birkaç dakika sürebilir. Whisper'ın `(Müzik)` yazması çoğu zaman denetçi hatasıdır; yeni istek atmadan önce kaydı cümle cümle dinlet.
- `kayitlar/dyatlov-Rasalgethi-yedek.flac`: Dyatlov'un kullanılmayan ikinci okuması.

## Anahtarlar
Bulut oturumunda Gemini anahtarı ağ vekilinden otomatik eklenir (`x-goog-api-key`); kullanıcıdan isteme. Başka makinede `GEMINI_API_KEY` ortam değişkeni okunur.

## Dosyalar
| Yol | İçerik |
|---|---|
| `uret.py` | Ana komut |
| `ayarlar.json` · `ses_dene.py` | Ses ayarları · ses örneği üretme (`python3 ses_dene.py bolumler/dyatlov.json Charon Algieba`) |
| `KATALOG.md` | Bölüm JSON'unun bütün alanları. Senarist bunu sistem istemi olarak okur: motora özellik eklersen burayı da güncelle |
| `konular.json` | Konu kuyruğu (`bekliyor` / `yazildi`; `id` varsa hazır senaryo kullanılır) |
| `bolumler/*.json` | Bölüm senaryoları. `dyatlov.json` örnek alınır |
| `motor/motor.js` | Kamera, geçiş, ışık patlaması/alan derinliği/renk, kare çizimi |
| `motor/ortamlar.js` · `nesneler.js` | 3D ortamlar ve nesneler |
| `motor/grafik.js` | Altyazı ve hareketli grafikler |
| `.github/workflows/uret.yml` | Elle başlatılan yedek üretim; iki API anahtarı ister (henüz çalıştırılmadı) |

## Yeni bölüm eklemek
**Otomatik:** `konular.json`'a `{"konu":"…","durum":"bekliyor"}` ekle → `python3 uret.py --siradaki` (`ANTHROPIC_API_KEY` ya da `ant auth login` gerekir).
**Elle / Claude Code oturumunda (API anahtarı gerekmez):**
1. Olguları en az iki kaynaktan doğrula; doğrulanamayanı ve efsaneleri gerçek gibi yazma.
2. `KATALOG.md`'yi oku, `bolumler/<id>.json` yaz (110-150 kelime).
3. Doğrula: `python3 -c "import json;from gizem import senarist as s;print(s.dogrula(json.load(open('bolumler/<id>.json'))))"` → `[]` olmalı.
4. `--ses` ile süreye bak (50-65 sn), her sahneden **en çok bir** kare kontrol et, sonra render al.

## Kurallar
- Kare kontrolünü en aza indir: yeni bölümde tek `--kareler` turu yeter; değişmeyen sahneye yeniden bakma.
- Kan/ceset gösterme; ölüler ışık sütunuyla temsil edilir. Gerçek kişilere saygılı ol.
- Ses lisansı: `fahrettin` ve `fettah` modellerinin veri seti CC0. Piper `dfki` sesi CC BY-NC-SA'dır, gelir getiren kanalda KULLANMA.
- Yeni nesne = `nesneler.js` içindeki `N`'e fabrika fonksiyonu (`merkez` + `gun(lt,T0,cam)` döner) + sesi `kurgu.olaylar()` + `KATALOG.md` satırı.

## Kalan işler
- [x] Flannan Adası render edildi (57 sn, Rasalgethi, tek istek).
- [x] Depo: https://github.com/yaskem/gizem (herkese AÇIK; anahtar, e-posta gibi özel bilgi koyma). Kullanıcı doğrudan `main` dalına göndermeyi istedi.
- [ ] `senarist.yaz()` ve `konu_oner()` gerçek API çağrısıyla denenmedi (anahtar yoktu); doğrulayıcı ve hazır senaryolu kuyruk yalnız seslendirme başlangıcına kadar denendi.
- [ ] YouTube/Instagram/TikTok'a otomatik yükleme yok; video ve `paylasim.txt` elle yüklenir.
- [ ] Çeşitlilik: şehir, iç mekân ve uzay ortamları yok; kuyruktaki bazı konular (Wow! sinyali, dans salgını, Antikythera) bunlara ihtiyaç duyar.

## Ses seçimi
- Yeni bölümlerin sesi `Umbriel` (kullanıcının seçimi): doğal, sıcak, hafif meraklı ton. Fısıltılı/aşırı gizemli ton İSTENMİYOR. Ton çok az gizemli olabilir. Dyatlov ve Flannan da artık Umbriel; eski Rasalgethi kayıtları kullanılmıyor.
- D.B. Cooper seslendirildi (tek istek, 51 sn).

## Metin ve görüntü geri bildirimleri (kullanıcı)
- Dyatlov ve Flannan metinleri kopuk ve anlatım bozuk bulunduğu için yeniden yazıldı; `KATALOG.md` "Hikâye bağı" ve "Dil" maddelerine uy. Sayıları denetle (9 kişinin hepsi anlatılmalı), final sorusu herkesi kapsasın.
- Yer ve sayı anlatan bölümleri haritada göster (`rota` + `isik_sutunu`). Pelerinli `siluet` kadına benzetiliyor; insan için `takim:true` ya da `kisiler` kullan.

## Günlük üretim akışı (zamanlanmış Claude oturumu)
1. `./kur.sh` (modeller git'te yok). Sonra `konular.json`: ilk `bekliyor` konu; son bölümle aynı türdense bir sonrakini seç.
2. Gerçekleri en az iki kaynaktan doğrula, `KATALOG.md`'ye göre `bolumler/<id>.json` yaz (`ses` alanı gerekmez), `senarist.dogrula()` → `[]`.
3. Görüntüyü seslendirmeden önce denemek için kopya bir klasörde `ses_motoru: "piper"` kullan; en çok bir-iki tur kare bak.
4. `python3 uret.py bolumler/<id>.json` (tek Gemini isteği, ~7 dk render; arka planda çalıştır). 429 gelirse yeniden deneme, durumu bildir.
5. Konuyu `yazildi` yap; `bolumler`, `kayitlar`, `konular.json` commit edip `main`'e gönder. Videoyu, kapağı ve paylaşım metnini kullanıcıya gönder. Video dosyaları git'e girmez. Hiçbir platforma yükleme yapma.
