# Bölüm JSON kataloğu
Bir bölüm = `bolumler/<id>.json`. Üst alanlar: `id` (küçük harf, tire), `baslik` (≤70 karakter), `aciklama`, `etiketler` [5-8], `kaynaklar` [url, en az 2], `kapak_an` (sn), `ses` (isteğe bağlı Gemini sesi; yoksa ayarlar.json), `sahneler` [8-14].

## Anlatım (`metin`)
- Toplam 115-150 kelime (≈60 sn). Kısa, vurucu, konuşma dili cümleler. İlk cümle ≤14 kelime ve en çarpıcı gerçek. Kapanış: izleyiciye soru; mümkünse ilk cümleye dönen döngü.
- **Hikâye bağı:** ipuçlarını sıralama, birbirine bağla. Girişte bir soru aç, her sahne bir öncekinin sonucu ya da çelişkisi olsun ("ama", "oysa", "peki neden"), teori hangi ipucunu açıkladığını/açıklamadığını söylesin, final açılan soruya dönsün. Kişilerin adını ve onları insan yapan bir ayrıntıyı ver. Her ipucunun neden tuhaf olduğu anlaşılsın.
- **Dil:** metni bitince yüksek sesle okur gibi cümle cümle denetle. Her cümlede özne ve yüklem belli olsun; yanlış sözcüğe bağlanan niteleme ("yarı çıplak karanlığa kaçtı" ✗ → "yarı çıplak hâlde karanlığa kaçtı" ✓), belirsiz zamir ("bunu", "son dördü"), çeviri kokan ya da yarım cümle olmasın. Bir kısmı için doğru olanı hepsine yayma.
- `*kelime*` = kırmızı vurgu (sahne başına en çok 2 kelime; her kelimeyi ayrı yıldızla). Sayı/yabancı ad: `[1959|bin dokuz yüz elli dokuz]` (ekranda|okunuş). Cümle sonu noktalaması şart.
- Yalnız kaynaklı gerçekler; teori ise "olabilir", "iddiaya göre". Kan, ceset, aşağılama yok; ölüler ışık sütunuyla temsil edilir.

## Zamanlama
Her nesne/kamera/grafik/sfx öğesinde an, saniye yerine **kelimeye** bağlanır: `"kelime":"içeriden"` (o sahnenin metninde aynen geçmeli; 2. geçiş için `"bir#2"`), isteğe bağlı `"gecikme":0.3`. Grafikte bitiş: `"bitis_kelime"`. Sabit saniye için `"an":0.1`.

## Sahne alanları
`metin`, `ortam`, `nesneler`, `kamera`, `grafik`, `gecis` (flas|savrul|zoom|parazit|karart|kes), `gerilim` 0-1 (müzik), `sarsinti` [{kelime, guc 0.5-1.5}], `sfx` [{tip, kelime, ses 0-1}], `sessizlik` [{kelime, sure}], `bosluk` (sahne sonu es, sn), `poz` (pozlama, 1).

`ton`: anlatıcının o sahnedeki okuma biçimi, kısa İngilizce tarif (ör. "Near-whisper, haunting question."). Her sahnede ver; akışla birlikte değişsin.

**ortam** `{tip, zaman}` — tip: kar_dagi (`egim`, `agac`: sayı), orman (`kar`:0/1, `acik`: açıklık yarıçapı, `agac`:0 = ağaçsız kır/ada, `yagmur`:true), okyanus (`dalga` 0.5-2), col, harita (`deniz`:true, `tohum`, `renk`), masa, bosluk (`renk`). zaman: gece | firtina | safak | gunduz | kizil (masa/bosluk/harita'da gerekmez). `sis`: çarpan.

**nesneler** — hepsi `x`,`z` alır (metre; +z kameraya doğru, +x sağ). 0. nesne kameranın varsayılan hedefidir.
- cadir: don(rad), isik 0-1, yirtik + kelime (yırtılma anı), cokmus, gomulu, ezilme:{kelime}
- kisiler: adet, poz dur|yuru|kos|otur, yon(derece, 0=kameraya), dizilis sira|yan|halka|dagınık, canta, yalin (ince giyimli), fener, gizli (kelime anında belirir)
- ayak_izi: yollar, uzunluk, yon, yalin, canli (ilerleyerek belirir), hiz, parla
- agac (dev ağaç; boy) · ates (sonuk) · isik_sutunu: noktalar [[x,z],...] · esyalar (bot, çanta, konserve) · cig (kelime) · ev (sonuk; kelime=ışık söner) · siluet (kelime, boy; takim:true = takım elbiseli, kısa saçlı, evrak çantalı erkek; yoksa pelerinli figür)
- askilik (duvarda üç askı, durmuş saat, yalnız sağdakinde yağmurluk; adlar [3 ad]) → `bosluk` ortamında
- parasut (yukseklik; kelime=atlayış anı, iner) · kravat, evrak_cantasi (not [satırlar], kelime=not düşer), banknot (adet; deste) → `masa` ortamında, kamera "tepeden" · banknot eski:true → `col` ortamında kuma saçılmış çürük para
- kaburga (hologram göğüs kafesi; kelime=kırılma), radyasyon, soru → `bosluk` ortamında
- dosya → `masa` ortamında: baslik, satirlar [≤4], fotolar [≤3 alt yazı], kisi [her fotoğraftaki kişi sayısı], damga (kelime=vuruş). kamera "tepeden", yukseklik [10,8]
- rota → `harita` ortamında: noktalar [{x,z (-12..12), ad?, kelime?}], bitis_kelime. kamera "dron", mesafe [19,10], yukseklik [16,7]
- deniz_feneri (h≈18 m; kelime=ışık söner) · gemi (hiz, don, yelkensiz, buhar:true = bacalı buharlı gemi, sonuk, bat) → okyanus · ucak (yukseklik, hiz, dus + kelime)

**kamera** — tek nesne veya kelimeyle kesmeli liste (liste önerilir: 2,5-4 sn'de bir kesme). tip: yaklas, uzaklas, yorunge, dron, alcak, tepeden, yakin, takip. İsteğe bağlı: hedef (nesne sırası ya da [x,y,z]), aci [°,°], mesafe [m,m], yukseklik [m,m], kaydir [x,y,z], fov. Dikey kadraj dardır: çadır/insan 6-14 m, ev 12-18 m, gemi 24-34 m, fener 34-48 m, uçak 18-28 m.

**grafik** (üst bölge; aynı anda en çok 1; altyazı otomatiktir)
- sayi: deger, basla, birim, alt, boy(250-340), y(330-470), grupla:false (yıllarda) · baslik: metin · konum: metin, alt · damga: metin · termometre: basla, deger · mesafe: deger, birim, bas, son · etiketler: liste [{metin, kelime, isaret:"tik"?}] · alinti: metin, alt

**sfx** (çoğu ses otomatik eklenir: geçiş, yırtılma, damga, adım, ortam…). Elle: alt_vurus darbe savrulma yukselis(doruğu kelimeye denk gelir) ters kirilma parlama dusus gokgurultusu deklansor can nefes · sürekli: kalp saat radyo ugultu yagmur motor
