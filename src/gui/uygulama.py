"""Mini Foto Filtre — Tkinter grafik arayüzü."""

from pathlib import Path
from typing import Callable
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

from src.core import islemler as F

ARKA_PLAN = "#141b26"
BUTON_BG = "#243044"
BUTON_AKTIF = "#334561"
VURGU_BG = "#3b82c4"
YAZI_RENK = "#e8edf5"
IKINCIL_YAZI = "#9fb0c7"
GIRIS_BG = "#0d121a"

ORNEK_YOL = Path(__file__).resolve().parents[2] / "ornek" / "manzara.png"


class Uygulama:
    """Mini Foto Filtre ana pencere sınıfı."""

    def __init__(self, kok: tk.Tk) -> None:
        self.kok = kok
        self.kok.title("Mini Foto Filtre")
        self.kok.configure(bg=ARKA_PLAN)
        self.kok.resizable(False, False)

        # Görüntü alanı (Label)
        resim_cerceve = tk.Frame(kok, bg=ARKA_PLAN, padx=16, pady=12)
        resim_cerceve.pack()
        self.resim_etiketi = tk.Label(
            resim_cerceve,
            bg="#0d121a",
            bd=1,
            relief="solid",
            highlightthickness=1,
            highlightbackground="#3c4c63",
        )
        self.resim_etiketi.pack()

        # Kontrol alanı
        self.kontroller = tk.Frame(kok, bg=ARKA_PLAN, padx=12, pady=4)
        self.kontroller.pack(fill="x")

        # Üst çubuk: Aç · Sıfırla · Döndür · Aynala · Kaydet
        self._buton_cubugu(
            [
                ("📂 Aç", self.ac),
                ("↩ Sıfırla", self.sifirla),
                ("↻ Döndür", lambda: self.uygula(F.dondur, "Döndür")),
                ("⇄ Aynala", lambda: self.uygula(F.aynala, "Aynala")),
                ("💾 Kaydet", self.kaydet),
            ]
        )

        # Filtre buton çubukları
        self._buton_cubugu(
            [
                ("Gri", lambda: self.uygula(F.gri, "Gri")),
                ("Parlak +", lambda: self.uygula(lambda d: F.parlaklik(d, 40), "Parlak +")),
                ("Karart −", lambda: self.uygula(lambda d: F.parlaklik(d, -40), "Karart −")),
                ("Negatif", lambda: self.uygula(F.negatif, "Negatif")),
            ]
        )
        self._buton_cubugu(
            [
                ("Eşikle", lambda: self.uygula(lambda d: F.esik(d, 128), "Eşikle")),
                ("Sepya", lambda: self.uygula(F.sepya, "Sepya")),
                ("Bulanık", lambda: self.uygula(lambda d: F.bulanik(d, 3), "Bulanık")),
                ("Kenar", lambda: self.uygula(F.kenar, "Kenar")),
                ("Keskinleştir", lambda: self.uygula(F.keskinlestir, "Keskinleştir")),
            ]
        )

        # Damga satırı: metin kutusu + Damga Ekle butonu
        damga_cerceve = tk.Frame(self.kontroller, bg=ARKA_PLAN, pady=6)
        damga_cerceve.pack()
        self.damga_metni = tk.Entry(
            damga_cerceve,
            width=24,
            bg=GIRIS_BG,
            fg=YAZI_RENK,
            insertbackground=YAZI_RENK,
            relief="flat",
            font=("Segoe UI", 10),
            highlightthickness=1,
            highlightbackground="#34465e",
            highlightcolor=VURGU_BG,
        )
        self.damga_metni.insert(0, "© Adınız")
        self.damga_metni.pack(side="left", ipady=5, padx=(0, 6))
        tk.Button(
            damga_cerceve,
            text="Damga Ekle",
            command=self.damgala,
            bg=VURGU_BG,
            fg="#ffffff",
            activebackground="#4c93d6",
            activeforeground="#ffffff",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=14,
            pady=6,
            cursor="hand2",
            bd=0,
        ).pack(side="left")

        # Canlı parlaklık kaydırıcısı (Scale)
        kaydirici_cerceve = tk.Frame(self.kontroller, bg=ARKA_PLAN, pady=4)
        kaydirici_cerceve.pack(fill="x", padx=18)
        tk.Label(
            kaydirici_cerceve,
            text="Parlaklık",
            bg=ARKA_PLAN,
            fg=IKINCIL_YAZI,
            font=("Segoe UI", 9),
        ).pack(side="left", padx=(0, 8))
        self._kaydirici_guncelleniyor = False
        self.kaydirici = tk.Scale(
            kaydirici_cerceve,
            from_=-100,
            to=100,
            orient="horizontal",
            command=self.kaydir,
            bg=ARKA_PLAN,
            fg=YAZI_RENK,
            troughcolor=GIRIS_BG,
            activebackground=VURGU_BG,
            highlightthickness=0,
            bd=0,
            length=290,
            font=("Segoe UI", 8),
        )
        self.kaydirici.pack(side="left", fill="x", expand=True)

        # Alt durum çubuğu (her zaman en altta kalır)
        self.durum = tk.Label(
            kok,
            text="",
            bg=ARKA_PLAN,
            fg=IKINCIL_YAZI,
            font=("Segoe UI", 9),
            anchor="w",
            padx=14,
            pady=6,
        )
        self.durum.pack(side="bottom", fill="x")

        # Başlangıç fotoğrafını yükle
        self.orijinal = F.yukle(str(ORNEK_YOL))
        self.taban = self.orijinal.copy()
        self.dizi = self.orijinal.copy()
        self.tk_resim: ImageTk.PhotoImage | None = None

        self.goster()
        self._durum_guncelle(f"Açıldı: {ORNEK_YOL.name}")

    def _buton_cubugu(
        self,
        dugmeler: list[tuple[str, Callable[[], None]]],
        ebeveyn: tk.Widget | None = None,
    ) -> tk.Frame:
        """Verilen (metin, komut) çiftlerinden bir buton satırı oluşturur."""
        cerceve = tk.Frame(ebeveyn or self.kontroller, bg=ARKA_PLAN, pady=3)
        cerceve.pack()
        for metin, komut in dugmeler:
            tk.Button(
                cerceve,
                text=metin,
                command=komut,
                bg=BUTON_BG,
                fg=YAZI_RENK,
                activebackground=BUTON_AKTIF,
                activeforeground=YAZI_RENK,
                relief="flat",
                font=("Segoe UI", 9),
                padx=12,
                pady=6,
                cursor="hand2",
                bd=0,
            ).pack(side="left", padx=4)
        return cerceve

    def _kaydiriciyi_sifirla(self) -> None:
        """Yeni filtre/damga sonrası tabanı güncelleyip kaydırıcıyı 0'a döndürür."""
        self.taban = self.dizi.copy()
        self._kaydirici_guncelleniyor = True
        try:
            self.kaydirici.set(0)
        finally:
            self._kaydirici_guncelleniyor = False

    def uygula(self, fn: Callable, ad: str = "Filtre") -> None:
        """Bir çekirdek filtresini güncel görüntüye uygular ve ekranda gösterir."""
        self.dizi = fn(self.dizi)
        self._kaydiriciyi_sifirla()
        self.goster()
        self._durum_guncelle(f"Uygulandı: {ad}")

    def damgala(self) -> None:
        """Metin kutusundaki yazıyı fotoğrafın sağ alt köşesine damgalar."""
        metin = self.damga_metni.get()
        self.dizi = F.damga(self.dizi, metin)
        self._kaydiriciyi_sifirla()
        self.goster()
        self._durum_guncelle(f"Damga eklendi: {metin.strip() or '—'}")

    def kaydir(self, deger: str) -> None:
        """Kaydırıcı hareket ettikçe taban görüntüye anlık parlaklık uygular."""
        if self._kaydirici_guncelleniyor or not hasattr(self, "taban"):
            return
        miktar = int(float(deger))
        self.dizi = F.parlaklik(self.taban, miktar)
        self.goster()
        isaret = f"+{miktar}" if miktar > 0 else str(miktar)
        self._durum_guncelle(f"Parlaklık: {isaret}")

    def ac(self) -> None:
        """Dosya seçme penceresiyle yeni fotoğraf yükler."""
        yol = filedialog.askopenfilename(
            title="Fotoğraf Aç",
            filetypes=[
                ("Görüntü dosyaları", "*.png *.jpg *.jpeg *.bmp *.webp"),
                ("Tüm dosyalar", "*.*"),
            ],
        )
        if not yol:
            return
        try:
            self.orijinal = F.yukle(yol)
        except OSError as hata:
            messagebox.showerror("Dosya Açılamadı", f"Fotoğraf okunamadı:\n{hata}")
            return
        self.dizi = self.orijinal.copy()
        self._kaydiriciyi_sifirla()
        self.goster()
        self._durum_guncelle(f"Açıldı: {Path(yol).name}")

    def sifirla(self) -> None:
        """Tüm filtreleri geri alıp orijinal fotoğrafa döner."""
        self.dizi = self.orijinal.copy()
        self._kaydiriciyi_sifirla()
        self.goster()
        self._durum_guncelle("Sıfırlandı")

    def kaydet(self) -> None:
        """Güncel görüntüyü kullanıcının seçtiği dosyaya yazar."""
        yol = filedialog.asksaveasfilename(
            title="Fotoğrafı Kaydet",
            defaultextension=".png",
            filetypes=[
                ("PNG", "*.png"),
                ("JPEG", "*.jpg *.jpeg"),
                ("Tüm dosyalar", "*.*"),
            ],
        )
        if not yol:
            return
        try:
            F.kaydet(self.dizi, yol)
        except OSError as hata:
            messagebox.showerror("Kaydetme Hatası", f"Dosya kaydedilemedi:\n{hata}")
            return
        self._durum_guncelle(f"Kaydedildi: {Path(yol).name}")

    def goster(self) -> None:
        """Güncel numpy dizisini Tkinter penceresinde gösterir."""
        im = Image.fromarray(self.dizi)
        if im.width > 640 or im.height > 480:
            im.thumbnail((640, 480))
        # Önemli: referansı saklamazsak Python görüntüyü çöpe atar
        self.tk_resim = ImageTk.PhotoImage(im)
        self.resim_etiketi.config(image=self.tk_resim)

    def _durum_guncelle(self, mesaj: str) -> None:
        yukseklik, genislik = self.dizi.shape[:2]
        self.durum.config(text=f"{mesaj}  ·  {genislik}×{yukseklik} piksel")


def calistir() -> None:
    kok = tk.Tk()
    Uygulama(kok)
    kok.mainloop()
