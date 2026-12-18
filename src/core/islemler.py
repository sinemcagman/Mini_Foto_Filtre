"""ÇEKİRDEK: saf görüntü işlemleri.

Her filtre aynı kalıbı izler: numpy dizisi al -> hesapla -> numpy dizisi döndür.
Dizi biçimi (yükseklik, genişlik, 3), değerler 0-255. Pencere/buton bilmez.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


# ---------------------------------------------------------------- dosya
def yukle(yol: str) -> np.ndarray:
    """Dosyadan oku, RGB'ye çevir, numpy dizisi döndür."""
    with Image.open(yol) as im:
        im = ImageOps.exif_transpose(im)  # telefon fotoğrafı yan durmasın
        return np.array(im.convert("RGB"))


def kaydet(d: np.ndarray, yol: str) -> None:
    """numpy dizisini dosyaya yaz."""
    Image.fromarray(d.astype(np.uint8)).save(yol)


# ---------------------------------------------------------------- renk
def gri(d: np.ndarray) -> np.ndarray:
    """Gri tonlama. Göz yeşili en çok, maviyi en az görür: ağırlıklı ortalama."""
    g = 0.299 * d[:, :, 0] + 0.587 * d[:, :, 1] + 0.114 * d[:, :, 2]
    g = g.astype(np.uint8)
    return np.stack([g, g, g], axis=2)  # gri de RGB'dir: R=G=B


def parlaklik(d: np.ndarray, miktar: int) -> np.ndarray:
    """Her piksele 'miktar' ekle. int16 + clip, 255'i aşan değerin taşmasını önler."""
    sonuc = d.astype(np.int16) + miktar
    return np.clip(sonuc, 0, 255).astype(np.uint8)


def negatif(d: np.ndarray) -> np.ndarray:
    """Her değeri 255'ten çıkar: renkler tersine döner."""
    return (255 - d).astype(np.uint8)


def esik(d: np.ndarray, t: int = 128) -> np.ndarray:
    """Eşikleme: gri değeri t ve üstüyse BEYAZ, değilse SİYAH."""
    g = gri(d)[:, :, 0]
    bw = np.where(g >= t, 255, 0).astype(np.uint8)
    return np.stack([bw, bw, bw], axis=2)


def sepya(d: np.ndarray) -> np.ndarray:
    """Eski fotoğraf tonu: her yeni kanal, üç eski kanalın ağırlıklı toplamı."""
    r, g, b = d[:, :, 0], d[:, :, 1], d[:, :, 2]
    yr = 0.393 * r + 0.769 * g + 0.189 * b
    yg = 0.349 * r + 0.686 * g + 0.168 * b
    yb = 0.272 * r + 0.534 * g + 0.131 * b
    out = np.stack([yr, yg, yb], axis=2)
    return np.clip(out, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- hazır (Pillow)
def bulanik(d: np.ndarray, yaricap: float = 3) -> np.ndarray:
    """Gauss bulanıklığı: her piksel komşularının ortalamasına kayar."""
    return np.array(Image.fromarray(d).filter(ImageFilter.GaussianBlur(yaricap)))


def kenar(d: np.ndarray) -> np.ndarray:
    """Kenar bulma: komşu pikseller arasındaki ani değişimleri işaretler."""
    im = Image.fromarray(d).convert("L").filter(ImageFilter.FIND_EDGES)
    k = np.array(im).astype(np.uint8)
    return np.stack([k, k, k], axis=2)


def keskinlestir(d: np.ndarray) -> np.ndarray:
    """Bulanığın tersi: komşu pikseller arası farkları artırır."""
    return np.array(Image.fromarray(d).filter(ImageFilter.SHARPEN))
