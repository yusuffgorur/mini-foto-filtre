"""Mini Foto Filtre — Tkinter grafik arayüzü."""

from pathlib import Path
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
