import re
import sys

# Türkçe alfabe sıralaması (küçük harf)
# A, B, C, Ç, D, E, F, G, Ğ, H, I, İ, J, K, L, M, N, O, Ö, P, R, S, Ş, T, U, Ü, V, Y, Z
TURKCE_ALFABE_SIRASI = {
    'a': 0,  'b': 1,  'c': 2,  'ç': 3,  'd': 4,  'e': 5,  'f': 6,
    'g': 7,  'ğ': 8,  'h': 9,  'ı': 10, 'i': 11, 'j': 12, 'k': 13,
    'l': 14, 'm': 15, 'n': 16, 'o': 17, 'ö': 18, 'p': 19, 'r': 20,
    's': 21, 'ş': 22, 't': 23, 'u': 24, 'ü': 25, 'v': 26, 'y': 27, 'z': 28,
    'q': 29, 'w': 30, 'x': 31  
}

# Türkçe büyük→küçük harf dönüşümü 
TURKCE_KUCUK = {
    'A': 'a', 'B': 'b', 'C': 'c', 'Ç': 'ç', 'D': 'd', 'E': 'e', 'F': 'f',
    'G': 'g', 'Ğ': 'ğ', 'H': 'h', 'I': 'ı', 'İ': 'i', 'J': 'j', 'K': 'k',
    'L': 'l', 'M': 'm', 'N': 'n', 'O': 'o', 'Ö': 'ö', 'P': 'p', 'R': 'r',
    'S': 's', 'Ş': 'ş', 'T': 't', 'U': 'u', 'Ü': 'ü', 'V': 'v', 'Y': 'y',
    'Z': 'z', 'Q': 'q', 'W': 'w', 'X': 'x'
}


def kucuk_harf_tr(kelime):
    """Türkçe kurallarına göre kelimeyi küçük harfe çevirir."""
    return ''.join(TURKCE_KUCUK.get(harf, harf.lower()) for harf in kelime)


def harf_sirasi(harf):
    """Bir harfin Türkçe alfabe sırasındaki indeksini döndürür."""
    kucuk = TURKCE_KUCUK.get(harf, harf.lower())
    return TURKCE_ALFABE_SIRASI.get(kucuk, ord(kucuk) + 1000)


class KelimeHeap:
    """
    2 anahtarlı ikili heap (Binary Heap):

      Birincil anahtar  : Kelimenin ilk harfinin Türkçe alfabe sırası (artan → A köke yakın)
      İkincil anahtar   : Aynı harfle başlayan kelimeler için kelime frekansı (azalan → yüksek sayı köke yakın)

    """

    def __init__(self):
        self._veri = []    # Her eleman: [kelime_anahtar (küçük harf), adet]
        self._konum = {}   # kelime_anahtar -> _veri içindeki indeks

    #   İç yardımcı metotlar 

    def _oncelikli_mi(self, i, j):
        """_veri[i] öğesi _veri[j] öğesinden köke daha yakın olmalıysa True döner."""
        kelime_i, adet_i = self._veri[i]
        kelime_j, adet_j = self._veri[j]

        sira_i = harf_sirasi(kelime_i[0])
        sira_j = harf_sirasi(kelime_j[0])

        if sira_i != sira_j:
            return sira_i < sira_j   # Alfabede önce gelen harf → köke daha yakın
        return adet_i > adet_j       # Aynı harfte yüksek frekans → köke daha yakın

    def _yer_degistir(self, i, j):
        """İki düğümün yerini değiştirir ve konum sözlüğünü günceller."""
        ki = self._veri[i][0]
        kj = self._veri[j][0]
        self._konum[ki] = j
        self._konum[kj] = i
        self._veri[i], self._veri[j] = self._veri[j], self._veri[i]

    def _yukari_tasI(self, i):
        """Düğümü heap özelliği sağlanana kadar yukarı taşır."""
        while i > 0:
            ebeveyn = (i - 1) >> 1
            if self._oncelikli_mi(i, ebeveyn):
                self._yer_degistir(i, ebeveyn)
                i = ebeveyn
            else:
                break

    def _asagi_tasi(self, i):
        """Düğümü heap özelliği sağlanana kadar aşağı taşır."""
        n = len(self._veri)
        while True:
            en_iyi = i
            sol   = 2 * i + 1
            sag   = 2 * i + 2
            if sol < n and self._oncelikli_mi(sol, en_iyi):
                en_iyi = sol
            if sag < n and self._oncelikli_mi(sag, en_iyi):
                en_iyi = sag
            if en_iyi == i:
                break
            self._yer_degistir(i, en_iyi)
            i = en_iyi

    #   Kök çıkarma 

    def _koku_cikar(self):
        """Kök düğümü çıkarır ve [kelime, adet] listesi olarak döndürür."""
        if not self._veri:
            return None

        kok = self._veri[0][:]                  # Kopyasını al
        del self._konum[self._veri[0][0]]

        if len(self._veri) > 1:
            son = self._veri.pop()              # Son elemanı al ve çıkar
            self._veri[0] = son                 # Kök yerine koy
            self._konum[son[0]] = 0
            self._asagi_tasi(0)                 # Heap özelliğini yeniden sağla
        else:
            self._veri.pop()

        return kok

    #   Dışa açık metotlar 

    def ekle_veya_guncelle(self, kelime):
        """
        Kelimeyi heap'e ekler (adet=1) veya zaten varsa adedini 1 artırır.
        Heap, her çağrıda güncellenir.
        """
        anahtar = kucuk_harf_tr(kelime)

        # Yalnızca harf ile başlayan kelimeleri işle
        if not anahtar or not anahtar[0].isalpha():
            return

        if anahtar in self._konum:
            # Kelime heap'te mevcut → adedi artır ve yukarı taşı
            idx = self._konum[anahtar]
            self._veri[idx][1] += 1
            self._yukari_tasI(idx)          # Adet arttı → aynı harfli elemanlar arasında köke yaklaşabilir
        else:
            # Yeni kelime → sona ekle ve yukarı taşı
            self._veri.append([anahtar, 1])
            idx = len(self._veri) - 1
            self._konum[anahtar] = idx
            self._yukari_tasI(idx)

    def sirali_listele(self):
        """
        Tüm elemanları sıralı (önce A→Z, aynı harfte yüksek frekans önce) döndürür.
        Orijinal heap bozulmaz (geçici kopya üzerinde çalışır).
        """
        gecici = KelimeHeap()
        gecici._veri   = [eleman[:] for eleman in self._veri]
        gecici._konum  = dict(self._konum)

        sonuc = []
        while gecici._veri:
            sonuc.append(gecici._koku_cikar())
        return sonuc

    def __len__(self):
        return len(self._veri)


#   Dosya okuma 

def dosya_oku(yol):
    """Dosyayı farklı kodlamalarla okumayı dener; başarılı olunca metni döndürür."""
    for kodlama in ('utf-8', 'utf-8-sig', 'cp1254', 'latin-1'):
        try:
            with open(yol, 'r', encoding=kodlama) as f:
                return f.read()
        except FileNotFoundError:
            print(f"Hata: '{yol}' dosyası bulunamadı.")
            sys.exit(1)
        except UnicodeDecodeError:
            continue

    print("Hata: Dosya kodlaması okunamadı.")
    sys.exit(1)


#    Ana program 

def main():
    # Windows terminalinde Türkçe karakter desteği
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

    # Komut satırı argümanı veya kullanıcı girişi
    if len(sys.argv) >= 2:
        dosya_yolu = sys.argv[1]
    else:
        dosya_yolu = input("TXT dosyasının yolunu giriniz: ").strip()

    metin = dosya_oku(dosya_yolu)

    # Türkçe harfler dahil sadece harf dizilerini çıkar (noktalama, rakam yok)
    kelimeler = re.findall(r"[a-zA-ZçğışöüÇĞIİŞÖÜ]+", metin)

    if not kelimeler:
        print("Dosyada kelime bulunamadı.")
        return

    heap = KelimeHeap()

    # Her kelime okunduğunda heap güncellenir
    for kelime in kelimeler:
        heap.ekle_veya_guncelle(kelime)

    # Sıralı çıktı: A→Z, aynı harfte en fazla geçenden en aza
    sonuclar = heap.sirali_listele()

    print(f"\nToplam {len(sonuclar)} benzersiz kelime bulundu.\n")
    print(f"{'Kelime':<25} {'Adet':>5}")
    print("-" * 32)
    for kelime, adet in sonuclar:
        print(f"{kelime:<25} {adet:>5}")


if __name__ == "__main__":
    main()
