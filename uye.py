"""
YouTube Katıl (Kanal Üyeliği) - Kullanıcı Adı Bulucu

YouTube Studio'dan indirilen üye listesi CSV dosyasındaki her üyenin
kanal sayfasını ziyaret eder, @kullanıcı adını (handle) bulur ve sonucu
yeni bir CSV dosyasına kaydeder. İsteğe bağlı olarak yasaklı kelimeleri
yıldızlarla sansürler.

Kullanım:
    python uye.py
    python uye.py -i uyeler.csv -o kullanici_adlari.csv
    python uye.py --bekleme 0.5 --yasakli yasakli_kelimeler.txt
"""

import argparse
import csv
import os
import re
import sys
import time
import urllib.parse

try:
    import requests
except ImportError:
    print("Gerekli 'requests' kütüphanesi yüklü değil. Yüklemek için:\n"
          "    pip install -r requirements.txt")
    sys.exit(1)

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"),
    "Accept-Language": "tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7",
}
COOKIES = {"CONSENT": "YES+cb.20210328-17-p0.en+FX+478"}

# Önce kanalın kendi handle'ını gösteren alanlara bakılır, en son genel aramaya düşülür.
HANDLE_DESENLERI = [
    re.compile(r'"vanityChannelUrl"\s*:\s*"https?://(?:www\.)?youtube\.com/@([\w.%\-·]+)"'),
    re.compile(r'"canonicalBaseUrl"\s*:\s*"/@([\w.%\-·]+)"'),
    re.compile(r'youtube\.com/@([\w.%\-·]+)'),
]


def yasakli_kelimeleri_yukle(dosya):
    """Her satırda bir kelime olacak şekilde yasaklı kelime listesini okur."""
    if not dosya or not os.path.exists(dosya):
        return []
    with open(dosya, encoding="utf-8-sig") as f:
        return [s.strip().lower() for s in f
                if s.strip() and not s.strip().startswith("#")]


def nick_sansurle(nick, yasakli_kelimeler):
    """Nick içindeki yasaklı kelimeleri (büyük/küçük harf duyarsız) yıldızlar."""
    for kelime in yasakli_kelimeler:
        nick = re.sub(re.escape(kelime), lambda m: "*" * len(m.group(0)),
                      nick, flags=re.IGNORECASE)
    return nick


def kullanici_adini_cek(oturum, kanal_url):
    """Kanal sayfasından @handle'ı döndürür; bulunamazsa None."""
    try:
        yanit = oturum.get(kanal_url, timeout=15)
    except requests.RequestException:
        return None
    if yanit.status_code != 200:
        return None
    for desen in HANDLE_DESENLERI:
        eslesme = desen.search(yanit.text)
        if eslesme:
            # %C3%BC gibi kodlanmış karakterleri (Türkçe harfler) düzeltir
            return urllib.parse.unquote(eslesme.group(1))
    return None


def satirlari_oku(girdi):
    """
    YouTube Studio üye CSV'sini okur. Sütun sırası (TR/EN fark etmez):
    0: Üye adı, 1: Profil bağlantısı, 2: Seviye, ..., 5: Son güncelleme (durum)
    """
    with open(girdi, encoding="utf-8-sig", newline="") as f:
        for satir in csv.reader(f):
            if len(satir) >= 3 and "youtube.com/channel" in satir[1]:
                yield {
                    "ad": satir[0].strip(),
                    "url": satir[1].strip(),
                    "seviye": satir[2].strip(),
                    "durum": satir[5].strip() if len(satir) > 5 else "",
                }


def main():
    # Windows konsolunda emoji/Türkçe karakterli nickler hata vermesin
    for akis in (sys.stdout, sys.stderr):
        try:
            akis.reconfigure(errors="replace")
        except AttributeError:
            pass

    p = argparse.ArgumentParser(
        description="YouTube kanal üyelerinin @kullanıcı adlarını CSV'ye kaydeder.")
    p.add_argument("-i", "--girdi", default="uyeler.csv",
                   help="YouTube Studio'dan indirilen üye CSV dosyası (varsayılan: uyeler.csv)")
    p.add_argument("-o", "--cikti", default="kullanici_adlari.csv",
                   help="Sonuç dosyası (varsayılan: kullanici_adlari.csv)")
    p.add_argument("-y", "--yasakli", default="yasakli_kelimeler.txt",
                   help="Sansürlenecek kelimeler dosyası (varsayılan: yasakli_kelimeler.txt)")
    p.add_argument("-b", "--bekleme", type=float, default=1.0,
                   help="İstekler arası bekleme süresi, saniye (varsayılan: 1)")
    args = p.parse_args()

    if not os.path.exists(args.girdi):
        print(f"'{args.girdi}' bulunamadı.\n"
              "YouTube Studio > Kazanç > Üyelikler > Üyelerin listesi kısmından "
              "CSV'yi indirip bu klasöre 'uyeler.csv' adıyla kaydedin.")
        sys.exit(1)

    yasakli = yasakli_kelimeleri_yukle(args.yasakli)
    uyeler = list(satirlari_oku(args.girdi))
    if not uyeler:
        print("CSV içinde üye bulunamadı. Dosyanın YouTube Studio üye listesi olduğundan emin olun.")
        sys.exit(1)

    print(f"{len(uyeler)} üye bulundu, kullanıcı adları çekiliyor...\n")
    oturum = requests.Session()
    oturum.headers.update(HEADERS)
    oturum.cookies.update(COOKIES)

    sonuclar = []
    for sira, uye in enumerate(uyeler, 1):
        handle = kullanici_adini_cek(oturum, uye["url"])
        # Handle bulunamazsa kanal adı kullanılır
        nick = nick_sansurle(handle or uye["ad"], yasakli)
        print(f"[{sira}/{len(uyeler)}] {uye['ad']} -> {nick}"
              + ("" if handle else "  (handle bulunamadı, kanal adı kullanıldı)"))
        sonuclar.append([uye["ad"], nick, uye["seviye"], uye["durum"]])
        if sira < len(uyeler):
            time.sleep(args.bekleme)

    sonuclar.sort(key=lambda x: x[2])

    with open(args.cikti, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Kanal Adı", "Kullanıcı Adı", "Üyelik Seviyesi", "Durum"])
        w.writerows(sonuclar)

    print(f"\nTamamlandı! {len(sonuclar)} üye '{args.cikti}' dosyasına kaydedildi.")


if __name__ == "__main__":
    main()
