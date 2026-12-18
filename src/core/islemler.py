"""ÇEKİRDEK: saf görüntü işlemleri.

Her filtre aynı kalıbı izler: numpy dizisi al -> hesapla -> numpy dizisi döndür.
Dizi biçimi (yükseklik, genişlik, 3), değerler 0-255. Pencere/buton bilmez.
"""
from collections import deque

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


# ---------------------------------------------------------------- damga
def _yazi_tipi(boyut: int):
    try:
        return ImageFont.truetype("arialbd.ttf", boyut)
    except OSError:  # Windows dışında Arial olmayabilir
        return ImageFont.load_default(boyut)


def damga(d: np.ndarray, metin: str = "© Sinem") -> np.ndarray:
    """Sağ alt köşeye yarı saydam şerit üzerinde yazı basar."""
    metin = metin.strip()
    if not metin:
        return d.copy()
    im = Image.fromarray(d).convert("RGBA")
    # 1) ayrı, tamamen ŞEFFAF bir katman
    katman = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ciz = ImageDraw.Draw(katman)

    # yazı fotoğrafla orantılı olsun; uzun metin sığana kadar küçülsün
    boyut = max(10, min(im.size) // 12)
    while True:
        font = _yazi_tipi(boyut)
        sol, ust, sag, alt = ciz.textbbox((0, 0), metin, font=font)
        bosluk = boyut // 2
        gen, yuk = sag - sol + 2 * bosluk, alt - ust + 2 * bosluk
        if gen <= im.width - 2 * bosluk or boyut <= 6:
            break
        boyut -= 1
    x, y = im.width - gen - bosluk, im.height - yuk - bosluk

    # 2) katmana yarı saydam şerit + beyaz yazı (son sayı = saydamlık)
    ciz.rectangle([x, y, x + gen, y + yuk], fill=(0, 0, 0, 110))
    ciz.text((x + bosluk - sol, y + bosluk - ust), metin,
             font=font, fill=(255, 255, 255, 235))
    # 3) iki katmanı üst üste bindir
    return np.array(Image.alpha_composite(im, katman).convert("RGB"))


# ---------------------------------------------------------------- geometri
def dondur(d: np.ndarray) -> np.ndarray:
    """90° saat yönünde döndür. Değerler değişmez, piksellerin YERİ değişir."""
    return np.rot90(d, k=-1).copy()


def aynala(d: np.ndarray) -> np.ndarray:
    """Yatay aynalama (sağ-sol)."""
    return np.fliplr(d).copy()


def dikey_aynala(d: np.ndarray) -> np.ndarray:
    """Dikey aynalama (üst-alt)."""
    return np.flipud(d).copy()


# ---------------------------------------------------------------- Sobel (konvolüsyon)
SOBEL_X = np.array([[-1, 0, 1],
                    [-2, 0, 2],
                    [-1, 0, 1]])   # soldan sağa değişim -> dikey kenarlar
SOBEL_Y = SOBEL_X.T                # yukarıdan aşağı değişim -> yatay kenarlar


def konvolusyon(kanal: np.ndarray, cekirdek: np.ndarray) -> np.ndarray:
    """3x3 çekirdeği görüntüde gezdir: her piksel = 9 komşunun ağırlıklı toplamı.

    Piksel piksel gezmek yerine bütün görüntüyü kaydırıp topluyoruz (kayan
    pencere); sonuç aynı, ama çok daha hızlı. Bulanık ve keskinleştir de aynı
    mantıktır, sadece çekirdekteki sayılar farklıdır.
    """
    y, g = kanal.shape
    genis = np.pad(kanal.astype(np.float32), 1, mode="edge")  # kenarlarda da komşu olsun
    toplam = np.zeros((y, g), np.float32)
    for i in range(3):
        for j in range(3):
            toplam += float(cekirdek[i, j]) * genis[i:i + y, j:j + g]
    return toplam


def sobel(d: np.ndarray) -> np.ndarray:
    """Sobel kenar bulma: yatay ve dikey değişimi Pisagor ile birleştir."""
    g = gri(d)[:, :, 0]
    gx = konvolusyon(g, SOBEL_X)
    gy = konvolusyon(g, SOBEL_Y)
    k = np.clip(np.sqrt(gx ** 2 + gy ** 2), 0, 255).astype(np.uint8)
    return np.stack([k, k, k], axis=2)


# ---------------------------------------------------------------- boya kovası (BFS)
def boya_kovasi(d: np.ndarray, x: int, y: int, renk, tolerans: int = 30) -> np.ndarray:
    """(x, y) pikselinden başla, rengi benzeyen komşulara yayılarak boya.

    Her piksel bir düğüm, 4 komşusu kenardır. Özyineleme büyük alanda
    'recursion limit' hatası verir; bu yüzden kuyruk (deque) ile BFS yapılır.
    """
    yukseklik, genislik = d.shape[:2]
    # tıklanan renge en çok 'tolerans' kadar uzak pikseller boyanabilir
    fark = np.abs(d.astype(np.int16) - d[y, x].astype(np.int16)).max(axis=2)
    uygun = (fark <= tolerans).tolist()  # düz liste, döngüde numpy'den hızlı
    ziyaret = [bytearray(genislik) for _ in range(yukseklik)]

    kuyruk = deque([(x, y)])
    ziyaret[y][x] = 1
    while kuyruk:
        px, py = kuyruk.popleft()  # popleft = BFS; pop olsaydı DFS olurdu
        for kx, ky in ((px + 1, py), (px - 1, py), (px, py + 1), (px, py - 1)):
            if (0 <= kx < genislik and 0 <= ky < yukseklik
                    and not ziyaret[ky][kx] and uygun[ky][kx]):
                ziyaret[ky][kx] = 1
                kuyruk.append((kx, ky))

    sonuc = d.copy()
    maske = np.array([np.frombuffer(satir, np.uint8) for satir in ziyaret], dtype=bool)
    sonuc[maske] = renk
    return sonuc


# ---------------------------------------------------------------- histogram
def histogram(d: np.ndarray) -> np.ndarray:
    """Her parlaklık değerinden (0-255) kaç piksel var? 256 sayı döndürür."""
    sayilar, _ = np.histogram(gri(d)[:, :, 0], bins=256, range=(0, 256))
    return sayilar
