# Mini Foto Filtre

**Python ile Programlama Atölyesi** kapsamında geliştirilen, katmanlı mimariye sahip masaüstü görüntü işleme uygulaması.

## Özellikler
- **Temel Piksel Filtreleri (`numpy`):** Gri tonlama (ağırlıklı ortalama), taşma korumalı parlaklık (`Parlak +` / `Karart −`), negatif, siyah-beyaz eşikleme (`esik`), sepya (renk karıştırma).
- **Hazır Filtreler (`Pillow`):** Gauss bulanıklaştırma, kenar bulma (`FIND_EDGES`), keskinleştirme (`SHARPEN`).
- **Geometrik İşlemler (`numpy`):** 90° saat yönünde döndürme (`np.rot90`) ve yatay aynalama (`np.fliplr`).
- **Yarı Saydam Damga (`RGBA` / `alpha_composite`):** Metin kutusundan alınan yazıyı sağ alt köşeye şeffaf siyah şerit üzerinde basar.
- **Boya Kovası & Sihirli Değnek (Graf Gezinme — BFS/DFS):**
  - Tıklanan pikselden başlayarak renk toleransı (`0–255`) içindeki 4-komşuları **ziyaret edildi matrisi** ve iteratif **BFS (kuyruk / `deque`)** veya **DFS (yığın / `list`)** ile gezer (özyineleme taşma sınırına takılmaz).
  - **Boya Kovası:** Bağlı bölgeyi seçilen dolgu rengiyle anında boyar.
  - **Sihirli Değnek:** Bağlı bölgeyi seçip sınırını önizlemede vurgular; ardından uygulanan filtreler ve canlı parlaklık kaydırıcısı yalnızca seçili bölgeyi etkiler (`Esc` veya `✕` ile seçim temizlenir).
- **Canlı Parlaklık Kaydırıcısı (`tk.Scale`):** `taban` koruması sayesinde kümülatif birikme olmadan `-100` ile `+100` arasında anlık önizleme.
- **Dosya İşlemleri:** Fotoğraf açma, tek tıkla orijinale sıfırlama ve PNG/JPEG olarak kaydetme.

## Klasör Yapısı
```text
foto_filtre/
├── main.py                # Giriş noktası (uygulamayı başlatır)
├── requirements.txt       # Bağımlılıklar (pillow, numpy)
├── src/
│   ├── core/islemler.py   # Saf görüntü işleme çekirdeği (arayüzden bağımsız)
│   └── gui/uygulama.py    # Tkinter penceresi ve olay yönetimi
└── ornek/manzara.png      # Örnek test fotoğrafı (320×240)
```

## Kurulum ve Çalıştırma
```bash
pip install -r requirements.txt
python main.py
```
