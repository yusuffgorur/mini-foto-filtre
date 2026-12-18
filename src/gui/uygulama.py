"""Mini Foto Filtre — Tkinter grafik arayüzü."""

from pathlib import Path
from typing import Callable
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
import numpy as np
from PIL import Image, ImageTk

from src.core import islemler as F

ARKA_PLAN = "#141b26"
BUTON_BG = "#243044"
BUTON_AKTIF = "#334561"
VURGU_BG = "#3b82c4"
DEGNEK_BG = "#7c5cbf"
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
        self.resim_etiketi.bind("<Button-1>", self._resme_tiklandi)

        # Etkileşimli araç durumu (Boya Kovası / Sihirli Değnek)
        self.arac_modu: str | None = None  # None | "kova" | "degnek"
        self.gezinme_yontemi: str = "bfs"  # "bfs" | "dfs"
        self.boya_rengi: tuple[int, int, int] = (230, 57, 70)
        self.secim_maskesi: np.ndarray | None = None
        self._gosterim_boyut: tuple[int, int] = (0, 0)
        self.kok.bind("<Escape>", lambda _e: self.secimi_temizle())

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

        # Boya Kovası / Sihirli Değnek (BFS/DFS graf gezinme) çubuğu
        graf_cerceve = tk.Frame(self.kontroller, bg=ARKA_PLAN, pady=4)
        graf_cerceve.pack()
        self.btn_kova = tk.Button(
            graf_cerceve,
            text="🪣 Boya Kovası",
            command=lambda: self._arac_sec("kova"),
            bg=BUTON_BG,
            fg=YAZI_RENK,
            activebackground=BUTON_AKTIF,
            activeforeground=YAZI_RENK,
            relief="flat",
            font=("Segoe UI", 9),
            padx=10,
            pady=5,
            cursor="hand2",
            bd=0,
        )
        self.btn_kova.pack(side="left", padx=3)

        self.btn_degnek = tk.Button(
            graf_cerceve,
            text="🪄 Sihirli Değnek",
            command=lambda: self._arac_sec("degnek"),
            bg=BUTON_BG,
            fg=YAZI_RENK,
            activebackground=BUTON_AKTIF,
            activeforeground=YAZI_RENK,
            relief="flat",
            font=("Segoe UI", 9),
            padx=10,
            pady=5,
            cursor="hand2",
            bd=0,
        )
        self.btn_degnek.pack(side="left", padx=3)

        self.btn_renk = tk.Button(
            graf_cerceve,
            text="Renk",
            command=self._renk_sec,
            bg="#e63946",
            fg="#ffffff",
            activebackground="#e63946",
            activeforeground="#ffffff",
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=9,
            pady=5,
            cursor="hand2",
            bd=0,
        )
        self.btn_renk.pack(side="left", padx=3)

        self.btn_yontem = tk.Button(
            graf_cerceve,
            text="BFS",
            command=self._yontem_degistir,
            bg=BUTON_BG,
            fg=YAZI_RENK,
            activebackground=BUTON_AKTIF,
            activeforeground=YAZI_RENK,
            relief="flat",
            font=("Segoe UI", 9, "bold"),
            padx=8,
            pady=5,
            cursor="hand2",
            bd=0,
        )
        self.btn_yontem.pack(side="left", padx=3)

        tk.Label(
            graf_cerceve,
            text="Tol:",
            bg=ARKA_PLAN,
            fg=IKINCIL_YAZI,
            font=("Segoe UI", 9),
        ).pack(side="left", padx=(5, 2))
        self.tolerans_var = tk.StringVar(value="30")
        tk.Spinbox(
            graf_cerceve,
            from_=0,
            to=255,
            increment=5,
            width=4,
            textvariable=self.tolerans_var,
            bg=GIRIS_BG,
            fg=YAZI_RENK,
            buttonbackground=BUTON_BG,
            insertbackground=YAZI_RENK,
            relief="flat",
            font=("Segoe UI", 9),
            highlightthickness=1,
            highlightbackground="#34465e",
        ).pack(side="left", padx=(0, 3))

        self.btn_secim_temizle = tk.Button(
            graf_cerceve,
            text="✕",
            command=self.secimi_temizle,
            bg=BUTON_BG,
            fg=IKINCIL_YAZI,
            activebackground=BUTON_AKTIF,
            activeforeground=YAZI_RENK,
            relief="flat",
            font=("Segoe UI", 9),
            padx=7,
            pady=5,
            cursor="hand2",
            bd=0,
        )
        self.btn_secim_temizle.pack(side="left", padx=2)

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

    def _arac_sec(self, mod: str) -> None:
        """Boya Kovası veya Sihirli Değnek modunu açar/kapatır."""
        self.arac_modu = None if self.arac_modu == mod else mod
        self.btn_kova.config(bg=VURGU_BG if self.arac_modu == "kova" else BUTON_BG)
        self.btn_degnek.config(bg=DEGNEK_BG if self.arac_modu == "degnek" else BUTON_BG)
        self.resim_etiketi.config(cursor="crosshair" if self.arac_modu else "")

        if self.arac_modu == "kova":
            self._durum_guncelle(f"Boya Kovası aktif ({self.gezinme_yontemi.upper()}) — fotoğrafa tıklayın")
        elif self.arac_modu == "degnek":
            self._durum_guncelle(f"Sihirli Değnek aktif ({self.gezinme_yontemi.upper()}) — bölge seçmek için tıklayın")
        else:
            self._durum_guncelle("Araç modu kapatıldı")

    def _renk_sec(self) -> None:
        """Boya kovası için dolgu rengini renk seçiciden alır."""
        baslangic = "#{:02x}{:02x}{:02x}".format(*self.boya_rengi)
        rgb, hex_renk = colorchooser.askcolor(color=baslangic, title="Boya Kovası Rengi")
        if not rgb or not hex_renk:
            return
        r, g, b = (int(round(c)) for c in rgb)
        self.boya_rengi = (r, g, b)
        parlak = 0.299 * r + 0.587 * g + 0.114 * b
        yazi = "#111827" if parlak > 155 else "#ffffff"
        self.btn_renk.config(bg=hex_renk, fg=yazi, activebackground=hex_renk, activeforeground=yazi)
        self._durum_guncelle(f"Dolgu rengi: {hex_renk.upper()}")

    def _yontem_degistir(self) -> None:
        """Graf gezinme algoritmasını BFS (kuyruk) ve DFS (yığın) arasında değiştirir."""
        self.gezinme_yontemi = "dfs" if self.gezinme_yontemi == "bfs" else "bfs"
        etiket = self.gezinme_yontemi.upper()
        self.btn_yontem.config(text=etiket)
        aciklama = "Kuyruk" if self.gezinme_yontemi == "bfs" else "Yığın"
        self._durum_guncelle(f"Gezinme yöntemi: {etiket} ({aciklama})")

    def _tolerans_al(self) -> int:
        try:
            deger = int(self.tolerans_var.get())
        except ValueError:
            deger = 30
        deger = max(0, min(255, deger))
        self.tolerans_var.set(str(deger))
        return deger

    def secimi_temizle(self) -> None:
        """Aktif Sihirli Değnek seçimini temizler."""
        if self.secim_maskesi is None and self.arac_modu is None:
            return
        self.secim_maskesi = None
        self.goster()
        self._durum_guncelle("Seçim temizlendi")

    def _resme_tiklandi(self, event: tk.Event) -> None:
        """Görüntü alanına tıklama koordinatını piksel konumuna çevirip aracı uygular."""
        if self.arac_modu is None:
            return
        disp_w, disp_h = self._gosterim_boyut
        if disp_w <= 0 or disp_h <= 0:
            return

        lbl_w = self.resim_etiketi.winfo_width()
        lbl_h = self.resim_etiketi.winfo_height()
        ox = max(0, (lbl_w - disp_w) // 2)
        oy = max(0, (lbl_h - disp_h) // 2)
        rel_x = event.x - ox
        rel_y = event.y - oy
        if not (0 <= rel_x < disp_w and 0 <= rel_y < disp_h):
            return

        orig_h, orig_w = self.dizi.shape[:2]
        px = min(orig_w - 1, int(rel_x * orig_w / disp_w))
        py = min(orig_h - 1, int(rel_y * orig_h / disp_h))
        self.piksel_isle(px, py)

    def piksel_isle(self, px: int, py: int) -> None:
        """Seçili araç moduna göre (px, py) pikselinde BFS/DFS işlemini yürütür."""
        tol = self._tolerans_al()
        etiket = self.gezinme_yontemi.upper()

        if self.arac_modu == "kova":
            onceki = self.dizi
            self.dizi = F.boya_kovasi(
                self.dizi,
                px,
                py,
                renk=self.boya_rengi,
                tolerans=tol,
                yontem=self.gezinme_yontemi,
            )
            degisen = int((onceki != self.dizi).any(axis=2).sum())
            self.secim_maskesi = None
            self._kaydiriciyi_sifirla()
            self.goster()
            self._durum_guncelle(f"Boya Kovası ({etiket}, tol={tol}): {degisen} piksel boyandı")
        elif self.arac_modu == "degnek":
            maske = F.sihirli_degnek_maskesi(
                self.dizi,
                px,
                py,
                tolerans=tol,
                yontem=self.gezinme_yontemi,
            )
            self.secim_maskesi = maske
            self.goster()
            self._durum_guncelle(f"Sihirli Değnek ({etiket}, tol={tol}): {int(maske.sum())} piksel seçildi")

    def _kaydiriciyi_sifirla(self) -> None:
        """Yeni filtre/damga sonrası tabanı güncelleyip kaydırıcıyı 0'a döndürür."""
        self.taban = self.dizi.copy()
        self._kaydirici_guncelleniyor = True
        try:
            self.kaydirici.set(0)
        finally:
            self._kaydirici_guncelleniyor = False

    def uygula(self, fn: Callable, ad: str = "Filtre") -> None:
        """Bir çekirdek filtresini güncel görüntüye (veya aktif seçime) uygular."""
        geometrik = fn in (F.dondur, F.aynala)
        if geometrik:
            self.secim_maskesi = None
            self.dizi = fn(self.dizi)
            ek = ""
        elif self.secim_maskesi is not None and self.secim_maskesi.shape == self.dizi.shape[:2]:
            filtreli = fn(self.dizi)
            sonuc = self.dizi.copy()
            sonuc[self.secim_maskesi] = filtreli[self.secim_maskesi]
            self.dizi = sonuc
            ek = " (seçili bölge)"
        else:
            self.dizi = fn(self.dizi)
            ek = ""
        self._kaydiriciyi_sifirla()
        self.goster()
        self._durum_guncelle(f"Uygulandı: {ad}{ek}")

    def damgala(self) -> None:
        """Metin kutusundaki yazıyı fotoğrafın sağ alt köşesine damgalar."""
        metin = self.damga_metni.get()
        self.dizi = F.damga(self.dizi, metin)
        self._kaydiriciyi_sifirla()
        self.goster()
        self._durum_guncelle(f"Damga eklendi: {metin.strip() or '—'}")

    def kaydir(self, deger: str) -> None:
        """Kaydırıcı hareket ettikçe taban görüntüye (veya seçili bölgeye) anlık parlaklık uygular."""
        if self._kaydirici_guncelleniyor or not hasattr(self, "taban"):
            return
        miktar = int(float(deger))
        parlak = F.parlaklik(self.taban, miktar)
        if self.secim_maskesi is not None and self.secim_maskesi.shape == self.taban.shape[:2]:
            sonuc = self.taban.copy()
            sonuc[self.secim_maskesi] = parlak[self.secim_maskesi]
            self.dizi = sonuc
        else:
            self.dizi = parlak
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
        self.secim_maskesi = None
        self.dizi = self.orijinal.copy()
        self._kaydiriciyi_sifirla()
        self.goster()
        self._durum_guncelle(f"Açıldı: {Path(yol).name}")

    def sifirla(self) -> None:
        """Tüm filtreleri geri alıp orijinal fotoğrafa döner."""
        self.secim_maskesi = None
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
        onizleme = self.dizi
        if self.secim_maskesi is not None and self.secim_maskesi.shape == self.dizi.shape[:2]:
            onizleme = self.dizi.copy()
            m = self.secim_maskesi
            # Seçili bölgeye hafif mavi vurgu
            onizleme[m] = (
                onizleme[m].astype(np.float32) * 0.78 + np.array([56, 189, 248], dtype=np.float32) * 0.22
            ).astype(np.uint8)
            # Seçim sınırını belirgin sarı çizgiyle vurgula
            ic = m.copy()
            ic[1:, :] &= m[:-1, :]
            ic[:-1, :] &= m[1:, :]
            ic[:, 1:] &= m[:, :-1]
            ic[:, :-1] &= m[:, 1:]
            ic[0, :] = ic[-1, :] = ic[:, 0] = ic[:, -1] = False
            sinir = m & ~ic
            onizleme[sinir] = (255, 230, 80)

        im = Image.fromarray(onizleme)
        if im.width > 640 or im.height > 480:
            im.thumbnail((640, 480))
        self._gosterim_boyut = (im.width, im.height)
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
