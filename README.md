# NS Demirdağ

<img src="simge.png" width="96" align="left" alt="">

Bozkırda geçen 3D açık dünya RPG. Bir obadan çıkarsın, atına biner, kasılır, silahını basar, Yada Taşı kırar, boyunu kurup sancak savaşına girersin. Dört soy var: Alp, Okçu, Kam, Lanetli.

1.2 sürümünde dünya baştan yapıldı: ağaçlar, çalılar, otlar ve kayalar gerçek taramalardan, ufukta Kaçkarların yükseklik verisinden sıradağlar. Koşu dik, çimler koşarken belirmez. 1.1 ile insanlar, hayvanlar ve sesler yenilenmişti.

Tek kişiliktir. Obada ve bozkırda gördüğün öbür oyuncular yapaydır.

<br clear="left">

![NS Demirdağ](dag/kapak.jpg)

## Telefona kur

1. [**NS-Demirdag.apk** dosyasını indir](https://github.com/sametak2802/ns-demirdag/raw/indir/NS-Demirdag.apk).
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
| `insan/`, `hayvan/` | İnsanları, kıyafetleri ve hayvanları hazırlayan betikler |
| `blender/`, `arac/`, `audio/` | Yapıları, araziyi, dokuları, simgeleri, müziği ve sesleri üreten betikler |
| `test/` | Playwright ile sahne ve oynayış denemeleri |
| `NOTLAR.md` | Çalışma notları: ne nerede, hangi deneme neye yarar |

Oyun içindeki başlıca modüller: `oyun.js` (kurulum, kamera, görevler, döngü), `savas.js` (dövüş), `soy.js` ve `lanet.js` (soyların becerileri), `yer.js`, `bitki.js`, `dunya.js` (arazi, bitki, gök), `koy.js` (oba), `boy.js` (boy ve sancak savaşı), `otoav.js` (oto av), `insan.js` ve `kisi.js` (insanlar), `hayvan.js` ve `dort.js` (hayvanlar, kürk), `hava.js` (yağmur, tipi), `ses.js` (adım ve doğa sesleri), `canta.js` (çanta, sandık), `duzen.js` (tuş yerleri), `veri.js` (bütün sayılar: yaratık, eşya, beceri, görev), `kabuk.js` (uygulama köprüsü, karakter taşıma).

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
- İnsan bedeni, yüz, saç ve sakal: [MakeHuman](http://www.makehumancommunity.org) çekirdek ve topluluk paketleri (CC0)
- İnsan hareketleri: [Mesh2Motion](https://mesh2motion.org) (CC0). İskelet ve devlerin hareketleri: [KayKit](https://kaylousberg.com), Kay Lousberg (CC0)
- Ağaç, çalı, ot ve kaya taramaları: [Poly Haven](https://polyhaven.com) (CC0): Pine Tree 01, Fir Tree 01, Fir Sapling, Island Tree 01 ve 02, Tree Small 02, Searsia Burchellii, Searsia Lucida, Quiver Tree 01, Shrub 02, Wild Rooibos Bush, Fern 02, Grass Medium 01 ve 02, Celandine, Dandelion, Nettle, Weed Plant 02, Rock Moss Set, Boulder 01, Namaqualand Boulder 02. `agac/` klasöründeki betikler bunları telefona uygun dal kartlarına çevirir
- Ufuktaki dağların yükseklik verisi: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) (Mapzen), SRTM ve GMTED2010, U.S. Geological Survey izniyle
- Zemin, gök ve kumaş dokuları: [Poly Haven](https://polyhaven.com), [ambientCG](https://ambientcg.com) (CC0)
- Ses kayıtları: [freesound.org](https://freesound.org), hepsi CC0. Kayıt numaraları `arac/sesler.py` içinde
- Kurt, "[Wolf](https://sketchfab.com/3d-models/6e3e38b674474dc8877a051e7c5794d7)", Tari Buttaccio ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). İskelet, kürk, renk ve göz eklendi. Ayı da bu ağdan yeniden biçimlendirildi
- Yaban domuzu, "[Boar](https://sketchfab.com/3d-models/fdd9a3b960994ee3938f3ae45c2bcb37)", Polynudj ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Duruşu düzeltildi, iskelet, kürk ve diş eklendi
- At, "[1801005 - Ping Pong](https://sketchfab.com/3d-models/f753ec2a20c24063ac0b9bccd04329b2)", Arty Lobster ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Sadeleştirildi, iskelet, yele, kuyruk ve koşum eklendi
- Yapılar, arazi, silahlar, zırhlar, öbür yaratıklar ve müzik bu oyun için betiklerle üretildi
