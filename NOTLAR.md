# Çalışma notları

Oyunu geliştirirken bakılacak yer. İsimler, yaratıklar, eşyalar ve harita bu oyuna özgüdür; başka bir oyunun adı, haritası, yaratığı ya da logosu kopyalanmaz.

## Dünya

- Tek açık dünya, 1536 x 1536 m. x doğu, z güney (kuzey = -z), su kotu y = 0. Yükseklik haritası 1024², 1,5 m aralık.
- Yerler: oba (0,330), orman (-480,130), çöl (480,130), karlı vadi (0,-260), yanan dağ (0,-640), Demir Kule (-262,-438), Gökgöl (196,505), sancak meydanı (96,200), Ağ Mağarası'nın ağzı (-384,173.5).
- Arazi: `arac/arazi.c` üretir, `arac/dunya_paket.py` `assets/yer.json` ve `bitki.json` olarak paketler.

## Modüller (`dag/`)

- `core.js` motor: çizim hattı, parçacık, ses, kontrol, kalite ayarı (`adapt`), kare sınırı (`ns-hiz`). Aslı `lib/core.js`, `python3 build.py dag` kopyalar ve dosya boyutlarını `oyun.js` içindeki `LIST`'e yazar.
- `oyun.js` kurulum, kamera, görev akışı, menüler, döngü. `ortak.js` modüllerin paylaştığı `O` nesnesi.
- `veri.js` bütün sayılar: `YAR` yaratık, `ESYA`, `BECS` beceri, `GOREV`, `SOY`, `RUH`, `TAS`.
- `esya.js` çanta, güç hesabı, basma, ganimet, kayıt (`oku`, `yaz`, `koyK`, `sil`; 3 yuva: `ns-demirdag-2`, `-1`, `-2`).
- `savas.js` dövüş, `soy.js` okçu ve kam, `lanet.js` Lanetli, `yoldas.js` kurt.
- `yer.js`, `bitki.js`, `dunya.js`, `koy.js` arazi, bitki örtüsü, gök, oba. `yol.js` yol bulma.
- `karakter.js` iki ayaklılar, `dort.js` dört ayaklılar, `bocek.js`, `ejder.js`, `malzeme.js`.
- `evren.js` ejderha dövüşü, `zindan.js` Demir Kule, `magara.js` Ağ Mağarası, `gecit.js` geçitler.
- `alpler.js` yapay oyuncular ve pazar, `boy.js` boy ve sancak savaşı, `baskin.js` obaya akın, `yagmur.js` Yada yağmuru, `tezgah.js` kendi tezgâhın ve sıralama, `okey.js` ile `okeykural.js`, `balik.js`, `ruh.js`, `hizmet.js` (kervan, boyama), `av.js` bölge avları.
- `otoav.js` oto av (T), `fare.js` klasik fare, `sinema.js` açılış, `arayuz.js` pencereler ve gösterge, `ikon.js` simgeler.
- `kabuk.js` telefon uygulamasıyla köprü (`window.NSKabuk`), ekran kenarı, klavye, karakter taşıma kodu.
- Modüller birbirini halka hâlinde içe aktarır: bir modülün en dış düzeyindeki kod başka modülün dışa verdiğine dokunmaz.

## Telefon uygulaması (`android/`)

- `AnaEkran.kt` oyunu `https://appassets.androidplatform.net/` adresinde, APK'nın içindeki dosyalardan açar. Sayfa internete çıkmaz.
- `NSKabuk`: `oku/yaz/sil` (SharedPreferences "kayit"), `pano/panoya`, `kenar`, `yon`, `hz`, `surum/yeni/indir`, `cik`.
- Oyundan uygulamaya: `nsGeri()` geri tuşu (1 harcandı, 0 çıkışa bırak), `nsDur(1|0)`, `nsKenar(sol, üst, sağ, alt, klavye)`.
- Derlerken `oyunuTopla` görevi `dag/` ile `kutuphane/`yi birleştirir, internet adreslerini yerel adrese çevirir.

## Denemeler

`npm i playwright three@0.187.0 @fontsource/alegreya-sc@5.2.7 @fontsource/alegreya-sans@5.2.7` sonrası kökten:

- `./test/kontrol.sh dag` sözdizimi.
- `node test/shot.mjs dag test/<ad>.mjs GEN YÜK [mob]` sahneyi elle ilerleyen saatle çalıştırır, kareyi `test/` içine yazar. `KL=1` klasik fareyi bırakır, `NOTEST=30` gerçek zamanlı.
- Sık kullanılanlar: `bot2` (oyunu baştan sona oynar; `SOY`, `DAK`), `fz` ve `fz2` (rastgele tuş ve tıklama), `oa` (oto av), `mg` (mağara), `k2` (kule), `e2` (ejderha), `b3` (sancak savaşı), `ts1` (karakter taşıma), `tl1` (telefon yatay), `pf3` (kare süresi).
- `node test/apk.mjs <assets/oyun>` APK'nın dosyalarını internet kapalı ve sahte `NSKabuk` ile açar.

## Yeni sürüm çıkarmak

1. `dag/` içinde değişikliği yap, `./test/kontrol.sh dag`.
2. `android/app/build.gradle.kts`: `surumAd`, `surumKod` artır.
3. `./gradlew :app:assembleRelease` (aynı imza anahtarıyla).
4. `arac/indir_dali.sh <apk> X.Y`: APK'yı ve `surum.txt` dosyasını `indir` dalına koyar. Bu dal tek kayıtlık tutulur, ana dal şişmez. Eski sürümü olan telefonda başlıkta "Yeni sürüm" düğmesi çıkar.

## Sıradaki fikirler

Maden, zor rakip boylar, gerçek arkadaşla oynama, at için uzak model.
