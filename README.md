# Dayanıklı REST API İstemcisi

## Problem
İnternetten veri çeken programlar yanlış adres, yoğun sunucu veya kopan bağlantı yüzünden çökebilir. Bu proje, hava durumu verisini çekerken bu hataları ayrı ayrı yakalayan, geçici hatalarda tekrar deneyen ve sonucu CSV'ye kaydeden bir Python istemcisidir.

## Veri kaynağı
- Hava durumu: [Open-Meteo](https://open-meteo.com/en/docs) (API anahtarı gerekmez). Erişim tarihi: 24.12.2026
- 429 ve 503 testleri: [httpbin](https://httpbin.org). Erişim tarihi: 24.12.2026

Projede kişisel veri veya API anahtarı kullanılmaz.

## Çalıştırma
```bash
git clone https://github.com/yazgiioztrk/dayanikli-api-istemcisi.git
cd dayanikli-api-istemcisi
pip install -r requirements.txt
python istemci.py
```

## Durum kodları
| Durum | Davranış |
|---|---|
| 200 | Veri CSV'ye yazılır |
| 400 | Parametre hatası bildirilir, tekrar denenmez |
| 404 | Adres hatası bildirilir, tekrar denenmez |
| 429 | Beklenir ve tekrar denenir |
| 5xx | Beklenir ve tekrar denenir |
| Zaman aşımı / bağlantı hatası | Beklenir ve tekrar denenir |

Toplam deneme sayısı ilk istek dahil 3'tür. Gönderilen her istek sayılır (bonus).

## Çıktılar
- `outputs/hava_durumu.csv`: saatlik sıcaklık ve nem
- `outputs/ozet.md`: en düşük, en yüksek ve ortalama sıcaklık
- `outputs/hata_kaydi.json`: hata senaryolarının sonuçları ve istek sayısı

## Sonuç
| Şehir | Kayıt | En düşük (°C) | En yüksek (°C) | Ortalama (°C) |
|---|---|---|---|---|
| Ankara | 72 | 1.3 | 14.5 | 6.4 |

Beş hata senaryosu da beklenen sonucu verdi (toplam 12 istek). Ayrıntılar: `outputs/hata_kaydi.json`

## Akış şeması
![Akış şeması](docs/akis_semasi.png)

## Sınırlılıklar
1. Denemeler arasındaki bekleme süresi sabittir; sunucunun önerdiği süre (`Retry-After`) okunmaz.
2. 429 ve 503 hataları Open-Meteo'da değil, httpbin test servisinde denenmiştir. httpbin kapalıysa bu senaryolar farklı sonuç verebilir.
3. Tek seferde yalnızca bir şehir sorgulanır.
4. Veriler tahmindir; program her çalıştığında değişebilir.
