"""ARAYÜZ: Tkinter penceresi. Filtre hesabı yapmaz, çekirdeği (F) çağırır."""
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from PIL import Image, ImageTk

from src.core import islemler as F

ORNEK = Path(__file__).resolve().parents[2] / "ornek" / "manzara.png"
ONIZLEME = (560, 360)  # ekranda en fazla bu boyut; kayıt orijinal boyutta
ZEMIN, BUTON, KOYU = "#1c232e", "#2a3443", "#10151d"
YAZI, SOLUK, MAVI = "#e8edf3", "#93a1b3", "#2f6a9e"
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
        ])
        self._buton_cubugu([
            ("Eşikle", lambda: self.uygula(lambda d: F.esik(d, 128))),
            ("Sepya", lambda: self.uygula(F.sepya)),
            ("Bulanık", lambda: self.uygula(lambda d: F.bulanik(d, 3))),
            ("Kenar", lambda: self.uygula(F.kenar)),
            ("Sobel", lambda: self.uygula(F.sobel)),
            ("Keskinleştir", lambda: self.uygula(F.keskinlestir)),
        ])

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


def calistir():
    kok = tk.Tk()
    Uygulama(kok)     # pencereyi kur
    kok.mainloop()    # olay döngüsü
