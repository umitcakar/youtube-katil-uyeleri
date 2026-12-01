# YouTube Katıl Üyeleri – Kullanıcı Adı Listesi

YouTube kanalınızdaki **Katıl (kanal üyeliği)** üyelerinin `@kullanıcı adlarını` bulup tek bir CSV dosyasına kaydeden basit bir Python aracı. Yayında üye teşekkür listesi göstermek, çekiliş yapmak veya üyeleri takip etmek için kullanabilirsiniz.

YouTube Studio'nun verdiği üye listesinde sadece kanal adı ve kanal linki bulunur. Bu araç her üyenin kanal sayfasını ziyaret ederek gerçek `@handle`'ını bulur.

## Özellikler

- YouTube Studio üye CSV'sini okur, her üyenin `@kullanıcı adını` çeker
- Türkçe karakterli kullanıcı adlarını düzgün gösterir
- Kullanıcı adı bulunamazsa kanal adını kullanır
- `yasakli_kelimeler.txt` içindeki kelimeleri yıldızlarla sansürler (yayın için)
- Sonuçları üyelik seviyesine göre sıralar
- API anahtarı veya giriş gerektirmez

## Kurulum

1. [Python 3.8+](https://www.python.org/downloads/) kurun (kurulumda **"Add Python to PATH"** seçeneğini işaretleyin).
2. Bu depoyu indirin: yeşil **Code** butonu → **Download ZIP**, sonra klasöre çıkarın.
3. Gerekli kütüphaneyi kurun (Windows'ta `baslat.bat` bunu otomatik yapar):

   ```
   pip install -r requirements.txt
   ```

## Kullanım

1. **YouTube Studio** → **Kazanç** (Para kazanma) → **Üyelikler** → **Üyelerin listesi** bölümünden üye listesini **CSV** olarak indirin.
2. İndirdiğiniz dosyayı bu klasöre **`uyeler.csv`** adıyla kaydedin.
3. Windows'ta **`baslat.bat`** dosyasına çift tıklayın. (veya terminalde `python uye.py`)
4. Sonuçlar **`kullanici_adlari.csv`** dosyasına yazılır:

   | Kanal Adı | Kullanıcı Adı | Üyelik Seviyesi | Durum |
   |-----------|---------------|-----------------|-------|
   | Örnek Üye | ornekuye      | Seviye 1        | Katıldı |

Dosyanın formatını görmek için [`ornek_uyeler.csv`](ornek_uyeler.csv) dosyasına bakabilirsiniz.

### Gelişmiş seçenekler

```
python uye.py -i uyeler.csv -o kullanici_adlari.csv -y yasakli_kelimeler.txt -b 1
```

| Seçenek | Açıklama | Varsayılan |
|---------|----------|------------|
| `-i`, `--girdi` | YouTube Studio'dan indirilen CSV | `uyeler.csv` |
| `-o`, `--cikti` | Sonuç dosyası | `kullanici_adlari.csv` |
| `-y`, `--yasakli` | Sansürlenecek kelimeler dosyası | `yasakli_kelimeler.txt` |
| `-b`, `--bekleme` | İstekler arası bekleme (saniye) | `1` |

## Sansür listesi

`yasakli_kelimeler.txt` dosyasına her satıra bir kelime yazın. Bu kelimeleri içeren kullanıcı adlarında ilgili kısım `*` ile değiştirilir (büyük/küçük harf fark etmez). Sansür istemiyorsanız dosyayı boşaltın.

## Notlar

- Üye CSV dosyaları kişisel veri içerdiği için `.gitignore` ile depoya eklenmez.
- Araç YouTube'un herkese açık kanal sayfalarını okur; YouTube sayfa yapısını değiştirirse kullanıcı adı bulunamayabilir. Bu durumda kanal adı kullanılır.
- Çok fazla üyeniz varsa YouTube'un istekleri sınırlamaması için `--bekleme` değerini düşürmeyin.

---

## English

A small Python tool that reads the channel-membership CSV exported from **YouTube Studio** (Earn → Memberships → Members list), visits each member's channel page, finds their `@handle`, optionally censors words from `yasakli_kelimeler.txt`, and writes everything to `kullanici_adlari.csv`.

```
pip install -r requirements.txt
python uye.py -i members.csv -o handles.csv
```

## Lisans / License

[MIT](LICENSE)
