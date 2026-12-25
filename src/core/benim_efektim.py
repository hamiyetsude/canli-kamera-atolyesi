# ADIM 5 — kendi efektin. Tek kural: kare alır, AYNI BOYUTTA kare döndürür (uint8).
# t = program başlayalı geçen saniye; zamanla değişen efektler için.
from __future__ import annotations

import numpy as np


def popart(kare: np.ndarray, t: float) -> np.ndarray:
    """Örnek: kareyi küçült, dört köşeye farklı renk sırasıyla koy."""
    k = kare[::2, ::2]
    ust = np.hstack([k, 255 - k])
    alt = np.hstack([k[:, :, [1, 2, 0]], k[:, :, [2, 0, 1]]])
    return np.vstack([ust, alt])


def ayna_yuz(kare: np.ndarray, t: float) -> np.ndarray:
    """Sol yarıyı yatay ters çevirip sağ yarıya yansıt."""
    sonuc = kare.copy()
    yari = kare.shape[1] // 2
    sonuc[:, kare.shape[1] - yari:] = kare[:, :yari][:, ::-1]
    return sonuc


def hayalet(kare: np.ndarray, t: float) -> np.ndarray:
    """Kırmızı kanalı sola, mavi kanalı sağa kaydırarak renk ayrışması verir."""
    sonuc = kare.copy()
    sonuc[:, :, 0] = np.roll(kare[:, :, 0], -12, axis=1)
    sonuc[:, :, 2] = np.roll(kare[:, :, 2], 12, axis=1)
    return sonuc


def piksel(kare: np.ndarray, t: float) -> np.ndarray:
    """Her 16×16 bloğu tek renge indirgeyerek piksel sanatı görünümü verir."""
    h, w = kare.shape[:2]
    kucuk = kare[::16, ::16]
    return kucuk.repeat(16, axis=0).repeat(16, axis=1)[:h, :w].astype(np.uint8)


def termal(kare: np.ndarray, t: float) -> np.ndarray:
    """Parlaklığa göre koyu maviden sarıya/beyaza termal renk haritası uygular."""
    gri = (
        0.299 * kare[:, :, 0]
        + 0.587 * kare[:, :, 1]
        + 0.114 * kare[:, :, 2]
    )
    r = np.interp(gri, [0, 85, 170, 255], [20, 180, 250, 255])
    g = np.interp(gri, [0, 85, 170, 255], [10, 20, 160, 255])
    b = np.interp(gri, [0, 85, 170, 255], [120, 140, 20, 120])
    return np.stack([r, g, b], axis=2).astype(np.uint8)


def dalga(kare: np.ndarray, t: float) -> np.ndarray:
    """Her satırı zamana bağlı sinüs dalgası kadar yatayda kaydırır."""
    h, w = kare.shape[:2]
    y = np.arange(h)[:, None]
    x = np.arange(w)[None, :]
    kayma = (12 * np.sin(y / 25.0 + 4.0 * t)).astype(np.int32)
    yeni_x = (x + kayma) % w
    return kare[y, yeni_x].copy()


# Yeni efektini yazınca buraya ekle: "isim": fonksiyon
EFEKTLER = {
    "Pop-art": popart,
    "Ayna yüz": ayna_yuz,
    "Hayalet": hayalet,
    "Piksel": piksel,
    "Termal": termal,
    "Dalga": dalga,
}
