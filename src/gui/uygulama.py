"""ARAYÜZ: Tkinter penceresi. Filtre hesabı yapmaz, çekirdeği (F) çağırır."""
import tkinter as tk
from pathlib import Path
from tkinter import colorchooser, filedialog, messagebox

from PIL import Image, ImageTk

from src.core import islemler as F

ORNEK = Path(__file__).resolve().parents[2] / "ornek" / "manzara.png"
ONIZLEME = (560, 360)  # ekranda en fazla bu boyut; kayıt orijinal boyutta
ZEMIN, BUTON, KOYU = "#1c232e", "#2a3443", "#10151d"
YAZI, SOLUK, MAVI = "#e8edf3", "#93a1b3", "#2f6a9e"
CUBUK = "#ffd43b"
TURLER = [("Fotoğraflar", "*.png *.jpg *.jpeg *.bmp *.gif *.webp"),
          ("Tüm dosyalar", "*.*")]


class Uygulama:
    def __init__(self, kok):
        self.kok = kok
        kok.title("Mini Foto Filtre")
        kok.configure(bg=ZEMIN)
        kok.resizable(False, False)

        # sabit boyutlu alan: foto dönünce butonlar yer değiştirmesin
        alan = tk.Frame(kok, bg=ZEMIN, width=ONIZLEME[0] + 20, height=ONIZLEME[1] + 10)
        alan.pack_propagate(False)
        alan.pack(padx=10, pady=(10, 4))
        self.resim_etiketi = tk.Label(alan, bg=ZEMIN, bd=0, padx=0, pady=0)
        self.resim_etiketi.bind("<Button-1>", self.resme_tikla)
        self.resim_etiketi.pack(expand=True)

        self._buton_cubugu([
            ("Aç", self.ac),
            ("Sıfırla", self.sifirla),
            ("↻ Döndür", lambda: self.uygula(F.dondur)),
            ("⇄ Aynala", lambda: self.uygula(F.aynala)),
            ("⇅ Dikey Aynala", lambda: self.uygula(F.dikey_aynala)),
            ("Kaydet", self.kaydet),
        ])
        self._buton_cubugu([
            ("Gri", lambda: self.uygula(F.gri)),
            ("Parlak +", lambda: self.uygula(lambda d: F.parlaklik(d, 40))),
            ("Karart −", lambda: self.uygula(lambda d: F.parlaklik(d, -40))),
            ("Negatif", lambda: self.uygula(F.negatif)),
            ("Histogram", self.histogram_ac),
        ])
        self._buton_cubugu([
            ("Eşikle", lambda: self.uygula(lambda d: F.esik(d, 128))),
            ("Sepya", lambda: self.uygula(F.sepya)),
            ("Bulanık", lambda: self.uygula(lambda d: F.bulanik(d, 3))),
            ("Kenar", lambda: self.uygula(F.kenar)),
            ("Sobel", lambda: self.uygula(F.sobel)),
            ("Keskinleştir", lambda: self.uygula(F.keskinlestir)),
        ])

        # boya kovası satırı: aç/kapa düğmesi + renk + tolerans
        cerceve = tk.Frame(kok, bg=ZEMIN)
        cerceve.pack(pady=3)
        self.kova_acik = False
        self.kova_rengi = (255, 80, 80)
        self.kova_dugmesi = self._buton(cerceve, "Boya Kovası", self.kova_degistir)
        self.renk_dugmesi = self._buton(cerceve, "Renk", self.renk_sec, "#ff5050")
        tk.Label(cerceve, text="Tolerans", bg=ZEMIN, fg=SOLUK).pack(side="left", padx=6)
        self.tolerans = tk.Scale(cerceve, from_=0, to=150, orient="horizontal",
                                 length=200, bg=ZEMIN, fg=YAZI, troughcolor=KOYU,
                                 highlightthickness=0)
        self.tolerans.set(30)
        self.tolerans.pack(side="left")

        # damga satırı
        cerceve = tk.Frame(kok, bg=ZEMIN)
        cerceve.pack(pady=6)
        self.damga_metni = tk.Entry(cerceve, width=24, bg=KOYU, fg=YAZI,
                                    insertbackground=YAZI, relief="flat",
                                    font=("Segoe UI", 11))
        self.damga_metni.insert(0, "© Sinem")
        self.damga_metni.pack(side="left", ipady=5, padx=4)
        self._buton(cerceve, "Damga Ekle", self.damgala, MAVI)

        # canlı parlaklık kaydırıcısı
        cerceve = tk.Frame(kok, bg=ZEMIN)
        cerceve.pack()
        tk.Label(cerceve, text="Parlaklık", bg=ZEMIN, fg=SOLUK).pack(side="left", padx=6)
        self.kaydirici = tk.Scale(cerceve, from_=-100, to=100, orient="horizontal",
                                  length=320, command=self.kaydir, bg=ZEMIN, fg=YAZI,
                                  troughcolor=KOYU, highlightthickness=0)
        self.kaydirici.pack(side="left")

        self.durum = tk.Label(kok, bg=ZEMIN, fg=SOLUK, anchor="w")
        self.durum.pack(fill="x", padx=12, pady=(4, 8))

        self.hist_pencere = None
        self._dosya_yukle(ORNEK)

    # ------------------------------------------------------------ parçalar
    def _buton(self, cerceve, metin, komut, renk=BUTON):
        b = tk.Button(cerceve, text=metin, command=komut, bg=renk, fg=YAZI,
                      activebackground=MAVI, activeforeground="white", relief="flat",
                      padx=12, pady=5, font=("Segoe UI", 10))
        b.pack(side="left", padx=3)
        return b

    def _buton_cubugu(self, butonlar):
        cerceve = tk.Frame(self.kok, bg=ZEMIN)
        cerceve.pack(pady=3)
        for metin, komut in butonlar:
            self._buton(cerceve, metin, komut)

    # ------------------------------------------------------------ görüntü
    def goster(self):
        im = Image.fromarray(self.dizi)  # numpy -> PIL
        im.thumbnail(ONIZLEME)           # sadece ekrandaki kopya küçülür
        # self.tk_resim'de saklamazsak Python resmi siler, alan boş görünür
        self.tk_resim = ImageTk.PhotoImage(im)
        self.resim_etiketi.config(image=self.tk_resim)
        y, g = self.dizi.shape[:2]
        self.durum.config(text=f"{self.dosya_adi}  ·  {g}×{y} piksel")
        self.histogram_ciz()

    def _yeni_taban(self, dizi):
        """Yeni kalıcı hâl: kaydırıcı bundan sonra bunun üzerine çalışır."""
        self.dizi = self.taban = dizi
        self.kaydirici.set(0)
        self.goster()

    def uygula(self, fn):
        self._yeni_taban(fn(self.dizi))

    def damgala(self):
        self.uygula(lambda d: F.damga(d, self.damga_metni.get()))

    def kaydir(self, deger):
        # hep tabana ekle ki parlaklık birikmesin
        self.dizi = F.parlaklik(self.taban, int(deger))
        self.goster()

    # ------------------------------------------------------------ boya kovası
    def kova_degistir(self):
        self.kova_acik = not self.kova_acik
        self.kova_dugmesi.config(bg=MAVI if self.kova_acik else BUTON)
        self.resim_etiketi.config(cursor="spraycan" if self.kova_acik else "")
        if self.kova_acik:
            self.durum.config(text="Boya Kovası açık: boyamak istediğin yere tıkla")
        else:
            self.goster()

    def renk_sec(self):
        rgb, kod = colorchooser.askcolor(color=self.renk_dugmesi["bg"], title="Boya rengi")
        if rgb:
            self.kova_rengi = tuple(int(v) for v in rgb)
            # açık renkte siyah, koyu renkte beyaz yazı okunur
            yazi = "black" if sum(self.kova_rengi) > 380 else "white"
            self.renk_dugmesi.config(bg=kod, fg=yazi)

    def resme_tikla(self, olay):
        if not self.kova_acik:
            return
        # ekrandaki (küçültülmüş) konumu gerçek piksele çevir
        y, g = self.dizi.shape[:2]
        px = min(g - 1, max(0, olay.x * g // self.tk_resim.width()))
        py = min(y - 1, max(0, olay.y * y // self.tk_resim.height()))
        self.durum.config(text="Boyanıyor…")
        self.kok.update_idletasks()
        self.uygula(lambda d: F.boya_kovasi(d, px, py, self.kova_rengi, self.tolerans.get()))

    # ------------------------------------------------------------ dosya
    def _dosya_yukle(self, yol):
        self.orijinal = F.yukle(yol)  # hiç değişmeyen kopya
        self.dosya_adi = Path(yol).name
        self.sifirla()

    def ac(self):
        yol = filedialog.askopenfilename(filetypes=TURLER)
        if yol:
            try:
                self._dosya_yukle(yol)
            except OSError as hata:
                messagebox.showerror("Açılamadı", f"Bu dosya fotoğraf olarak açılamadı.\n{hata}")

    def sifirla(self):
        self._yeni_taban(self.orijinal.copy())

    def kaydet(self):
        yol = filedialog.asksaveasfilename(
            defaultextension=".png", filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg")])
        if yol:
            try:
                F.kaydet(self.dizi, yol)
            except (OSError, ValueError) as hata:
                messagebox.showerror("Kaydedilemedi", str(hata))
            else:
                self.durum.config(text=f"Kaydedildi: {yol}")

    # ------------------------------------------------------------ histogram
    def histogram_ac(self):
        if self.hist_pencere is None or not self.hist_pencere.winfo_exists():
            self.hist_pencere = tk.Toplevel(self.kok, bg=ZEMIN)
            self.hist_pencere.title("Histogram")
            self.hist_pencere.resizable(False, False)
            self.tuval = tk.Canvas(self.hist_pencere, width=552, height=270,
                                   bg=KOYU, highlightthickness=0)
            self.tuval.pack(padx=10, pady=10)
        self.hist_pencere.lift()
        self.histogram_ciz()

    def histogram_ciz(self):
        if self.hist_pencere is None or not self.hist_pencere.winfo_exists():
            return
        sayilar = F.histogram(self.dizi)
        en_cok = sayilar.max()
        sol, taban_y, boy = 20, 235, 200
        t = self.tuval
        t.delete("all")
        for deger, adet in enumerate(sayilar):
            # karekök ölçek: tek bir yüksek çubuk diğerlerini ezmesin
            h = boy * float(adet / en_cok) ** 0.5
            x = sol + deger * 2
            t.create_rectangle(x, taban_y - h, x + 2, taban_y, fill=CUBUK, width=0)
        t.create_line(sol, taban_y, sol + 512, taban_y, fill=SOLUK)
        for deger in (0, 64, 128, 192, 255):
            t.create_text(sol + deger * 2, taban_y + 14, text=deger, fill=SOLUK)
        t.create_text(sol, 14, anchor="w", fill=SOLUK,
                      text="Yatay: parlaklık (0 siyah, 255 beyaz) · Dikey: piksel sayısı (√)")
        t.create_text(sol + 512, 14, anchor="e", fill=YAZI,
                      text=f"Ortalama: {F.gri(self.dizi).mean():.0f}")


def calistir():
    kok = tk.Tk()
    Uygulama(kok)     # pencereyi kur
    kok.mainloop()    # olay döngüsü
