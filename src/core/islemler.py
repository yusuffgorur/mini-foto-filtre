"""Saf görüntü işleme çekirdeği: numpy dizisi alır, numpy dizisi döndürür."""

from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


def yukle(yol: str) -> np.ndarray:
    """Dosyadan oku, RGB'ye çevir, numpy dizisi döndür."""
    return np.array(Image.open(yol).convert("RGB"))


def kaydet(d: np.ndarray, yol: str) -> None:
    """numpy dizisini dosyaya yaz."""
    Image.fromarray(d.astype(np.uint8)).save(yol)


# =====================================================================


def gri(d: np.ndarray) -> np.ndarray:
    """Gri tonlama. Göz yeşili en çok, maviyi en az görür; bu yüzden
    ağırlıklı ortalama: 0.299*R + 0.587*G + 0.114*B."""
    g = 0.299 * d[:, :, 0] + 0.587 * d[:, :, 1] + 0.114 * d[:, :, 2]
    g = g.astype(np.uint8)
    return np.stack([g, g, g], axis=2)  # üç kanala kopyala (gri de RGB'dir)


def parlaklik(d: np.ndarray, miktar: int) -> np.ndarray:
    """Her piksele 'miktar' ekle/çıkar. 0-255 dışına taşmayı 'clip' önler
    (yoksa 260 değeri 4'e döner = beyaz yerine siyah noktalar)."""
    sonuc = d.astype(np.int16) + miktar
    return np.clip(sonuc, 0, 255).astype(np.uint8)


def negatif(d: np.ndarray) -> np.ndarray:
    """Negatif: her değeri 255'ten çıkar. Siyah↔beyaz, renkler tersine döner."""
    return (255 - d).astype(np.uint8)


def esik(d: np.ndarray, t: int = 128) -> np.ndarray:
    """Eşikleme: önce gri yap, sonra her piksel t'den büyükse BEYAZ değilse SİYAH.
    Fotoğrafı saf siyah-beyaza indirger (ara ton yok)."""
    g = gri(d)[:, :, 0]
    bw = np.where(g >= t, 255, 0).astype(np.uint8)
    return np.stack([bw, bw, bw], axis=2)


def sepya(d: np.ndarray) -> np.ndarray:
    """Sepya (eski fotoğraf tonu): her kanalı üç kanalın ağırlıklı toplamıyla
    yeniden hesapla. Bir 'renk karıştırma' örneği."""
    r, g, b = d[:, :, 0], d[:, :, 1], d[:, :, 2]
    yr = 0.393 * r + 0.769 * g + 0.189 * b
    yg = 0.349 * r + 0.686 * g + 0.168 * b
    yb = 0.272 * r + 0.534 * g + 0.131 * b
    out = np.stack([yr, yg, yb], axis=2)
    return np.clip(out, 0, 255).astype(np.uint8)


def bulanik(d: np.ndarray, yaricap: float = 3) -> np.ndarray:
    """Bulanıklaştırma (Gauss). Her piksel komşularının ortalamasına kayar;
    Pillow bu matematiği bizim için yapar."""
    im = Image.fromarray(d).filter(ImageFilter.GaussianBlur(yaricap))
    return np.array(im)


def kenar(d: np.ndarray) -> np.ndarray:
    """Kenar bulma: komşu pikseller arasındaki ani değişimleri işaretler.
    Pillow'un FIND_EDGES filtresiyle; sonuç tek kanalı üçe kopyalanır."""
    im = Image.fromarray(d).convert("L").filter(ImageFilter.FIND_EDGES)
    k = np.array(im).astype(np.uint8)
    return np.stack([k, k, k], axis=2)


def _yazi_tipi(boyut: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Türkçe karakterleri destekleyen sistem fontunu yükle; yoksa varsayılanı kullan."""
    for ad in ("segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(ad, boyut)
        except OSError:
            continue
    return ImageFont.load_default()


def damga(d: np.ndarray, metin: str = "© Foto Filtre") -> np.ndarray:
    """Fotoğrafın sağ alt köşesine yarı saydam siyah şerit ve beyaz damga basar."""
    metin = metin.strip()
    if not metin:
        return d.copy()

    im = Image.fromarray(d).convert("RGBA")
    # 1) ayrı, tamamen şeffaf bir katman
    katman = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ciz = ImageDraw.Draw(katman)

    font = _yazi_tipi(max(14, int(im.height * 0.068)))
    sol, ust, sag, alt = ciz.textbbox((0, 0), metin, font=font)
    metin_g, metin_y = sag - sol, alt - ust

    pad_x, pad_y = 8, 5
    kenar_bosluk = 8
    kutu_g = metin_g + 2 * pad_x
    kutu_y = metin_y + 2 * pad_y

    x0 = max(0, im.width - kutu_g - kenar_bosluk)
    y0 = max(0, im.height - kutu_y - kenar_bosluk)
    x1 = min(im.width, x0 + kutu_g)
    y1 = min(im.height, y0 + kutu_y)

    # 2) katmana yarı saydam şerit (%43 opak siyah) + beyaz yazı
    ciz.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 110))
    ciz.text((x0 + pad_x - sol, y0 + pad_y - ust), metin, font=font, fill=(255, 255, 255, 235))

    # 3) iki katmanı üst üste bindir
    return np.array(Image.alpha_composite(im, katman).convert("RGB"))


def dondur(d: np.ndarray) -> np.ndarray:
    """90° saat yönünde döndür. Piksel değerleri değişmez, yalnızca yerleri değişir.
    np.rot90 varsayılan olarak sola döndürür; k=-1 ile sağa (saat yönü) döndürürüz.
    .copy() ile diziyi yeniden bitişik (contiguous) yaparız ki Pillow sorunsuz göstersin."""
    return np.rot90(d, k=-1).copy()


def aynala(d: np.ndarray) -> np.ndarray:
    """Yatay aynalama (sağ-sol ters çevir). Geometrik bir işlemdir:
    piksel değerleri değişmez, her satır ters çevrilir. .copy() ile dizi bitişik kalır."""
    return np.fliplr(d).copy()


def keskinlestir(d: np.ndarray) -> np.ndarray:
    """Keskinleştirme. Bulanığın tersi: komşu pikseller arası farkları artırır,
    böylece kenarlar/ayrıntılar daha net görünür."""
    im = Image.fromarray(d).filter(ImageFilter.SHARPEN)
    return np.array(im)


def sihirli_degnek_maskesi(
    d: np.ndarray,
    x: int,
    y: int,
    tolerans: int = 30,
    yontem: str = "bfs",
) -> np.ndarray:
    """Tıklanan (x, y) pikselinden başlayıp renk toleransı içindeki 4-komşuları
    iteratif graf gezinme (BFS kuyruk / DFS yığın) ile bulur ve bool maske döndürür.

    Saf özyineleme (recursion) büyük bölgelerde Python özyineleme sınırına çarpıp
    çöker; bu yüzden açık kuyruk (deque) veya yığın (list) ve ziyaret matrisi kullanılır.
    """
    yukseklik, genislik = d.shape[:2]
    ziyaret = np.zeros((yukseklik, genislik), dtype=bool)

    if not (0 <= x < genislik and 0 <= y < yukseklik):
        return ziyaret

    yontem = yontem.lower()
    if yontem not in ("bfs", "dfs"):
        raise ValueError(f"Geçersiz gezinme yöntemi: {yontem!r} ('bfs' veya 'dfs' olmalı)")

    # Başlangıç pikselinin rengiyle Öklid uzaklığı tolerans içinde olan aday pikseller
    hedef = d[y, x].astype(np.int32)
    fark = d.astype(np.int32) - hedef
    uygun = (fark[:, :, 0] ** 2 + fark[:, :, 1] ** 2 + fark[:, :, 2] ** 2) <= tolerans * tolerans

    uygun_liste = uygun.tolist()
    ziyaret_liste = [[False] * genislik for _ in range(yukseklik)]
    ziyaret_liste[y][x] = True

    if yontem == "bfs":
        # BFS (Genişlik Öncelikli Arama): FIFO kuyruk (deque)
        kuyruk: deque[tuple[int, int]] = deque([(y, x)])
        while kuyruk:
            cy, cx = kuyruk.popleft()
            if cy > 0 and not ziyaret_liste[cy - 1][cx] and uygun_liste[cy - 1][cx]:
                ziyaret_liste[cy - 1][cx] = True
                kuyruk.append((cy - 1, cx))
            if cy + 1 < yukseklik and not ziyaret_liste[cy + 1][cx] and uygun_liste[cy + 1][cx]:
                ziyaret_liste[cy + 1][cx] = True
                kuyruk.append((cy + 1, cx))
            if cx > 0 and not ziyaret_liste[cy][cx - 1] and uygun_liste[cy][cx - 1]:
                ziyaret_liste[cy][cx - 1] = True
                kuyruk.append((cy, cx - 1))
            if cx + 1 < genislik and not ziyaret_liste[cy][cx + 1] and uygun_liste[cy][cx + 1]:
                ziyaret_liste[cy][cx + 1] = True
                kuyruk.append((cy, cx + 1))
    else:
        # DFS (Derinlik Öncelikli Arama): LIFO yığın (list)
        yigin: list[tuple[int, int]] = [(y, x)]
        while yigin:
            cy, cx = yigin.pop()
            if cy > 0 and not ziyaret_liste[cy - 1][cx] and uygun_liste[cy - 1][cx]:
                ziyaret_liste[cy - 1][cx] = True
                yigin.append((cy - 1, cx))
            if cy + 1 < yukseklik and not ziyaret_liste[cy + 1][cx] and uygun_liste[cy + 1][cx]:
                ziyaret_liste[cy + 1][cx] = True
                yigin.append((cy + 1, cx))
            if cx > 0 and not ziyaret_liste[cy][cx - 1] and uygun_liste[cy][cx - 1]:
                ziyaret_liste[cy][cx - 1] = True
                yigin.append((cy, cx - 1))
            if cx + 1 < genislik and not ziyaret_liste[cy][cx + 1] and uygun_liste[cy][cx + 1]:
                ziyaret_liste[cy][cx + 1] = True
                yigin.append((cy, cx + 1))

    ziyaret[:, :] = ziyaret_liste
    return ziyaret


def boya_kovasi(
    d: np.ndarray,
    x: int,
    y: int,
    renk: tuple[int, int, int] = (230, 57, 70),
    tolerans: int = 30,
    yontem: str = "bfs",
) -> np.ndarray:
    """Boya kovası (flood fill): tıklanan pikselden renk toleransı içinde
    komşulara yayılarak bölgeyi verilen RGB rengine boyar."""
    maske = sihirli_degnek_maskesi(d, x, y, tolerans=tolerans, yontem=yontem)
    sonuc = d.copy()
    sonuc[maske] = np.array(renk, dtype=np.uint8)
    return sonuc
