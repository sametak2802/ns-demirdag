# NS Demirdağ

<img src="simge.png" width="96" align="left" alt="">

Bozkırda geçen 3D açık dünya RPG. Bir obadan çıkarsın, atına biner, kasılır, silahını basar, Yada Taşı kırar, boyunu kurup sancak savaşına girersin. Dört soy var: Alp, Okçu, Kam, Lanetli.

Tek kişiliktir. Obada ve bozkırda gördüğün öbür oyuncular yapaydır.

<br clear="left">

![NS Demirdağ](dag/kapak.jpg)

## Telefona kur

1. [**NS-Demirdag.apk** dosyasını indir](https://github.com/sametak2802/ns-demirdag/releases/latest/download/NS-Demirdag.apk).
2. İnen dosyaya dokun. "Bilinmeyen kaynak" uyarısı çıkarsa **Ayarlar**'a bas, izin ver.
3. **Yükle** de, aç.

Android 8 ve üstü gerekir. Oyun internetsiz çalışır, kayıt telefonda durur. Yeni sürüm çıkınca aynı yerden indirip üstüne kurarsın, karakterin silinmez.

Tarayıcıda açtığın bir karakteri taşımak için iki tarafta da başlıktaki **Karakter taşı** düğmesini kullan: birinde kodu kopyala, öbüründe yapıştır.

## Klasörler

| Klasör | İçinde ne var |
|---|---|
| `dag/` | Oyunun kendisi: `index.html`, `stil.css`, modüller, `assets/` |
| `android/` | Telefon uygulaması. Tek ekran: `AnaEkran.kt` |
| `kutuphane/` | APK'nın içine giren three.js 0.187 ve Alegreya yazı tipleri |
| `lib/core.js` | Oyun motoru. Değişince `python3 build.py dag` ile `dag/core.js` olur |
| `blender/`, `arac/`, `audio/` | Modelleri, araziyi, simgeleri ve sesleri üreten betikler |
| `test/` | Playwright ile sahne ve oynayış denemeleri |
| `NOTLAR.md` | Çalışma notları: ne nerede, hangi deneme neye yarar |

Oyun içindeki başlıca modüller: `oyun.js` (kurulum, kamera, görevler, döngü), `savas.js` (dövüş), `soy.js` ve `lanet.js` (soyların becerileri), `yer.js`, `bitki.js`, `dunya.js` (arazi, bitki, gök), `koy.js` (oba), `boy.js` (boy ve sancak savaşı), `otoav.js` (oto av), `veri.js` (bütün sayılar: yaratık, eşya, beceri, görev), `kabuk.js` (uygulama köprüsü, karakter taşıma).

## Bilgisayarda çalıştır

```bash
python3 -m http.server 8000 -d dag
```

Sonra tarayıcıda `http://localhost:8000` adresini aç. Bu yolda three.js ve yazı tipleri internetten gelir.

## APK derle

`android/` klasörünü Android Studio ile aç ya da:

```bash
cd android
./gradlew :app:assembleDebug
```

Yayın sürümü için `android/imza.properties` dosyası gerekir (depoya girmez):

```
IMZA_DOSYA=/yol/ns-demirdag.jks
IMZA_SIFRE=...
```

Ardından `./gradlew :app:assembleRelease`. Her yeni sürümde `android/app/build.gradle.kts` içindeki `surumAd` ve `surumKod` artar. Aynı anahtarla imzalanmayan sürüm telefonda eskisinin üstüne kurulmaz.

Uygulama kabuğunun denemeleri: `./gradlew :app:testReleaseUnitTest`. APK'nın içindeki dosyaları tarayıcıda denemek için: `node test/apk.mjs <açılmış APK>/assets/oyun`.

## Kullanılan parçalar

- [three.js](https://threejs.org) (MIT)
- Alegreya SC, Alegreya Sans yazı tipleri (SIL Open Font License)
- İnsan iskeleti ve hareketleri: [KayKit](https://kaylousberg.com) Adventurers ve Skeletons paketleri, Kay Lousberg (CC0)
- Modeller, arazi, dokular, müzik ve sesler bu oyun için betiklerle üretildi
