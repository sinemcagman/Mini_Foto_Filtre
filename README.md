# Mini Foto Filtre

Python ile yazılmış bir masaüstü fotoğraf düzenleme uygulaması. Bir fotoğraf açıp filtre uygulayabilir, üzerine damga basabilir ve sonucu kaydedebilirsiniz. *Python ile Programlama* dersindeki atölye çalışması için hazırlandı.

![Uygulama penceresi: sepya filtresi ve damga](ekran/uygulama.png)

## Özellikler

| Grup | Özellikler |
|---|---|
| Dosya | Aç, Kaydet, Sıfırla |
| Renk | Gri, Parlak +, Karart −, Negatif, Eşikle, Sepya |
| Hazır filtreler (Pillow) | Bulanık, Kenar, Keskinleştir |
| Geometri | Döndür (90° sağa), Aynala, Dikey Aynala |
| Damga | Yarı saydam şerit üzerine istenen yazı |
| Canlı ayar | Parlaklık kaydırıcısı (−100 / +100) |

Sunumun "Uygulamayı büyütün" bölümünden eklenenler:

- **Sobel ile kenar bulma:** 3×3 çekirdek görüntü üzerinde gezdirilir (konvolüsyon).
- **Boya Kovası:** Tıklanan pikselden başlayıp benzer renkli komşulara kuyrukla (BFS) yayılır. Rengi ve toleransı ayarlanabilir.
- **Histogram:** Parlaklık dağılımını çubuk grafikle gösterir, filtreler ve kaydırıcı değiştikçe yenilenir.

![Filtrelerin örnek fotoğraftaki sonuçları](ekran/filtreler.png)

Örnek fotoğrafın histogramı:

![Histogram penceresi](ekran/histogram.png)

## Kurulum ve çalıştırma

Python 3.10 veya üstü gerekir. Tkinter, Windows'ta Python ile birlikte gelir.

```bash
git clone https://github.com/sinemcagman/Mini_Foto_Filtre.git
cd Mini_Foto_Filtre
pip install -r requirements.txt
python main.py
```

Uygulama `ornek/manzara.png` ile açılır. Başka bir fotoğraf için **Aç** düğmesini kullanın; `ornek/kedi.jpg` denemek için hazırdır.

**Boya Kovası:** Düğmeye basıp aracı açın, rengi ve toleransı seçin, sonra fotoğrafta boyamak istediğiniz yere tıklayın.

## Proje yapısı

```
main.py                  uygulamayı başlatır
src/core/islemler.py     çekirdek: filtreler (numpy dizisi alır, numpy dizisi döndürür)
src/gui/uygulama.py      arayüz: Tkinter penceresi ve düğmeler
ornek/                   deneme fotoğrafları
ekran/                   bu sayfadaki görseller
```

Çekirdek pencereyi bilmez, arayüz de hesap yapmaz. Bu yüzden yeni bir filtre eklemek iki adımdır: `islemler.py` dosyasına fonksiyonu yazmak ve `uygulama.py` dosyasına bir düğme eklemek.

## Bilinen sınırlar

- Boya Kovası pikselleri tek tek gezdiği için çok büyük fotoğraflarda yavaştır (4000×3000 pikselin tamamı yaklaşık 13 saniye).
- HEIC (iPhone) dosyaları açılmaz, önce JPG'ye çevrilmelidir.
