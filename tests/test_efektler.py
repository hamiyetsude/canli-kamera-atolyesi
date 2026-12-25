"""Canlı Kamera Atölyesi — çekirdek fonksiyon ve örnek video testleri."""
from __future__ import annotations

from itertools import islice
from pathlib import Path

import numpy as np

from src.core import benim_efektim as B
from src.core import efektler as E
from src.core import islemler as F
from src.gui.kaynak import kareler

ORNEK_VIDEO = Path(__file__).resolve().parent.parent / "ornek" / "oda.mp4"


def _doldur(renk: tuple[int, int, int], h: int = 60, w: int = 80) -> np.ndarray:
    return np.full((h, w, 3), renk, np.uint8)


def test_hareket_maskesi_tasma_ve_mutlak_fark():
    a = np.full((4, 4), 105, np.uint8)
    b = np.full((4, 4), 100, np.uint8)
    c = np.full((4, 4), 60, np.uint8)

    # uint8 taşma hatası olmamalı (100 - 105 -> 5, 251 değil)
    assert not np.any(E.hareket_maskesi(a, b))
    assert np.all(E.hareket_maskesi(a, c))
    assert np.all(E.hareket_maskesi(c, a))
    assert E.hareket_maskesi(a, b).dtype == bool


def test_hareket_orani_yuzde():
    m = np.zeros((10, 10), bool)
    m[:5, :5] = True
    assert abs(E.hareket_orani(m) - 25.0) < 1e-6
    assert abs(E.hareket_orani(np.zeros((10, 10), bool))) < 1e-6
    assert abs(E.hareket_orani(np.ones((10, 10), bool)) - 100.0) < 1e-6


def test_hareket_kutusu_ve_gurultu_eleme():
    m = np.zeros((50, 60), bool)
    assert E.hareket_kutusu(m) is None

    m[10:20, 30:45] = True
    assert E.hareket_kutusu(m) == (30, 10, 44, 19)

    # Tekil gürültü pikseli en_az=3 filtresinden geçmemeli
    m[40, 5] = True
    assert E.hareket_kutusu(m) == (30, 10, 44, 19)


def test_alarm_guncelle_bekleme_suresi():
    al = E.Alarm(esik_orani=1.0, bekleme=2.0)
    assert al.guncelle(0.4, 0.0) is False
    assert al.guncelle(5.0, 0.0) is True
    assert al.guncelle(5.0, 1.0) is False
    assert al.guncelle(5.0, 2.5) is True
    assert al.guncelle(5.0, 3.0) is False


def test_renk_maskesi_dairesel_ton_ve_esikler():
    assert E.renk_maskesi(_doldur((30, 180, 70)), 68).all()
    assert not E.renk_maskesi(_doldur((40, 90, 200)), 68).any()
    # Kırmızı ton çemberin 0 / 179 sınırında
    assert E.renk_maskesi(_doldur((255, 0, 10)), 0).all()
    assert not E.renk_maskesi(_doldur((250, 250, 250)), 0).any()
    assert not E.renk_maskesi(_doldur((0, 20, 0)), 60).any()


def test_pelerin_maske_birlestirme():
    on = _doldur((10, 20, 30))
    arka = _doldur((200, 210, 220))
    m = np.zeros((60, 80), bool)
    m[:, :40] = True

    sonuc = E.pelerin(on, arka, m)
    assert (sonuc[:, :40] == arka[:, :40]).all()
    assert (sonuc[:, 40:] == on[:, 40:]).all()


def test_kendi_efektleri_boyut_tur_ve_degismeme():
    rng = np.random.default_rng(1)
    kare = rng.integers(0, 256, (480, 640, 3), dtype=np.uint8)
    assert len(B.EFEKTLER) >= 2

    for ad, fn in B.EFEKTLER.items():
        asil = kare.copy()
        sonuc = fn(kare, 1.5)
        assert isinstance(sonuc, np.ndarray), f"{ad}: ndarray döndürmeli"
        assert sonuc.shape == kare.shape, f"{ad}: boyut değişmiş {sonuc.shape}"
        assert sonuc.dtype == np.uint8, f"{ad}: dtype uint8 olmalı"
        assert np.array_equal(asil, kare), f"{ad}: giriş karesini değiştirmemeli"


def test_tek_sayili_boyutlarda_ayna_piksel_dalga():
    rng = np.random.default_rng(42)
    kare = rng.integers(0, 256, (101, 133, 3), dtype=np.uint8)
    for fn in (B.ayna_yuz, B.hayalet, B.piksel, B.termal, B.dalga):
        asil = kare.copy()
        sonuc = fn(kare, 0.75)
        assert sonuc.shape == kare.shape
        assert sonuc.dtype == np.uint8
        assert np.array_equal(asil, kare)


def test_dalga_zamanla_degisir():
    kare = np.zeros((100, 120, 3), dtype=np.uint8)
    kare[:, 40:60] = 255
    assert not np.array_equal(B.dalga(kare, 0.0), B.dalga(kare, 0.5))


def test_ornek_video_ile_ucdan_uca_akis():
    assert ORNEK_VIDEO.exists(), f"Örnek video bulunamadı: {ORNEK_VIDEO}"
    ornek_kareler = list(islice(kareler(str(ORNEK_VIDEO), gercek_hiz=False), 5))
    assert len(ornek_kareler) == 5

    ilk, ikinci = ornek_kareler[0], ornek_kareler[1]
    assert ilk.ndim == 3 and ilk.shape[2] == 3 and ilk.dtype == np.uint8

    # Adım 2: hazır filtreler
    for filtre in (F.gri, F.negatif, F.sepya, F.kenar, F.esik, F.bulanik):
        cikti = filtre(ilk)
        assert cikti.shape == ilk.shape
        assert cikti.dtype == np.uint8

    # Adım 3: hareket dedektörü
    once = E.hazirla(ilk)
    simdi = E.hazirla(ikinci)
    maske = E.hareket_maskesi(once, simdi)
    oran = E.hareket_orani(maske)
    assert maske.dtype == bool
    assert 0.0 <= oran <= 100.0
    cerceveli = E.cerceve_ciz(ikinci, E.hareket_kutusu(maske))
    assert cerceveli.shape == ikinci.shape

    # Adım 4: görünmezlik pelerini
    rm = E.temizle(E.renk_maskesi(ikinci, 60))
    pel = E.pelerin(ikinci, ilk, rm)
    assert pel.shape == ikinci.shape
    assert pel.dtype == np.uint8

    # Adım 5: özel efektler
    for fn in B.EFEKTLER.values():
        cikti = fn(ilk, 1.2)
        assert cikti.shape == ilk.shape
        assert cikti.dtype == np.uint8
