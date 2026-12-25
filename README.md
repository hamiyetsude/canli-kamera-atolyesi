# Canlı Kamera Atölyesi

Python, OpenCV, NumPy ve Pillow kullanılarak geliştirilmiş gerçek zamanlı görüntü işleme uygulaması. Kameradan (veya kamerası olmayanlar için hazır örnek videodan) alınan canlı kareler üzerinde filtreleme, hareket algılama, görünmezlik pelerini ve özel görsel efektler uygulanır.

## Proje Yapısı

```text
canli-kamera-atolyesi/
├── adim1_kamera.py          # Adım 1: Kamerayı açıp kareleri gösterme
├── adim2_filtreler.py       # Adım 2: Canlı filtreler (0-6 tuşları) ve FPS sayacı
├── adim3_hareket.py         # Adım 3: Hareket dedektörü ve otomatik alarm kaydı
├── adim4_pelerin.py         # Adım 4: HSV tabanlı görünmezlik pelerini
├── adim5_efektim.py         # Adım 5: Özel efektler galerisi
├── kontrol.py               # 7 maddelik otomatik kontrol scripti (7 / 7)
├── gereksinimler.txt        # Python bağımlılıkları
├── OKU-BENI.txt             # Atölye başlangıç notu
├── ornek/
│   └── oda.mp4              # Kamerasız test için 20 saniyelik örnek video
├── src/
│   ├── core/
│   │   ├── islemler.py      # Temel filtreler (gri, negatif, sepya, kenar, eşik, bulanık)
│   │   ├── efektler.py      # Hareket dedektörü ve pelerin çekirdek fonksiyonları
│   │   └── benim_efektim.py # Özel efektler (Pop-art, Ayna yüz, Hayalet, Piksel, Termal, Dalga)
│   └── gui/
│       └── kaynak.py        # Kamera/video kare üreteci ve RGB-BGR pencere yardımcıları
└── tests/
    └── test_efektler.py     # pytest birim ve uçtan uca testleri
```

## Kurulum

```bash
python -m venv .venv
.venv\Scripts\activate      # Linux/macOS: source .venv/bin/activate
python -m pip install -r gereksinimler.txt
```

## Çalıştırma ve Tuş Kısayolları

> Kameranız yoksa ilgili adım dosyasının başındaki `KAYNAK = 0` satırını `KAYNAK = "ornek/oda.mp4"` olarak değiştirip aynı şekilde çalıştırabilirsiniz.

| Adım | Komut | Açıklama | Tuşlar |
| --- | --- | --- | --- |
| 1. Kamera | `python adim1_kamera.py` | Canlı görüntüyü pencerede gösterir | `q`: çıkış |
| 2. Filtreler | `python adim2_filtreler.py` | Canlı filtre uygulama ve FPS gösterimi | `0`: Normal, `1`: Gri, `2`: Negatif, `3`: Sepya, `4`: Kenar, `5`: Eşik, `6`: Bulanık, `q`: çıkış |
| 3. Hareket | `python adim3_hareket.py` | Kare farkıyla hareket algılama, kırmızı kutu çizme ve alarm fotoğrafı kaydetme | `q`: çıkış |
| 4. Pelerin | `python adim4_pelerin.py` | HSV renk maskesiyle görünmezlik pelerini | `r`: ortadaki kareden renk seç, `b`: boş arka planı al/sıfırla, `q`: çıkış |
| 5. Efektim | `python adim5_efektim.py` | `src/core/benim_efektim.py` içindeki özel efektleri uygular | `Boşluk`: sıradaki efekt, `q`: çıkış |

### Özel Efektler (`src/core/benim_efektim.py`)

- **Pop-art**: Kareyi dört çeyreğe ayırıp farklı renk kanalı sıralarıyla birleştirir.
- **Ayna yüz**: Sol yarıyı sağ yarıya yatay olarak yansıtır.
- **Hayalet**: Kırmızı ve mavi kanalları ters yönlere kaydırarak renk ayrışması oluşturur.
- **Piksel**: 16×16 bloklama ile piksel sanatı görünümü verir.
- **Termal**: Parlaklığa göre termal renk haritası uygular.
- **Dalga**: Zamana bağlı sinüs dalgasıyla satırları yatayda kaydırır.

## Doğrulama ve Testler

Otomatik atölye kontrolü:

```bash
python kontrol.py
```

Tüm birim ve örnek video testleri:

```bash
python -m pytest -v
```

## Gizlilik Notu

Hareket dedektörünün otomatik kaydettiği fotoğraflar yalnızca yerel `cekilenler/` klasörüne yazılır ve `.gitignore` sayesinde Git/GitHub deposuna **eklenmez**. Başkalarının görüntüsünü kaydetmeden önce izin almayı ve işiniz bitince `cekilenler/` klasörünü silmeyi unutmayın.
