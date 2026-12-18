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
