"""Mini Foto Filtre — Tkinter grafik arayüzü."""

from pathlib import Path
from typing import Callable
import tkinter as tk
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

    def uygula(self, fn: Callable, ad: str = "Filtre") -> None:
        """Bir çekirdek filtresini güncel görüntüye uygular ve ekranda gösterir."""
        self.dizi = fn(self.dizi)
        self.goster()
        self._durum_guncelle(f"Uygulandı: {ad}")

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
