"""Dayanıklı REST API istemcisi: Open-Meteo'dan hava durumu çeker, CSV'ye kaydeder."""

import csv
import json
import time
from datetime import datetime
from pathlib import Path

import requests

# --- AYARLAR (sunumda canlı değişiklik için en uygun yer) ---
API_ADRESI = "https://api.open-meteo.com/v1/forecast"
YANLIS_ADRES = "https://api.open-meteo.com/v1/yanlis"
TEST_ADRESI = "https://httpbin.org/status"  # istenen durum kodunu döndüren test servisi

SEHIR = "Ankara"
ENLEM = 39.93
BOYLAM = 32.86

ZAMAN_ASIMI = 10   # bir cevap için en fazla kaç saniye beklenecek
DENEME_SAYISI = 3  # ilk istek dahil toplam deneme
BEKLEME = 1        # iki deneme arasında kaç saniye beklenecek

CIKTI_KLASORU = Path(__file__).parent / "outputs"

istek_sayaci = 0  # bonus: gönderilen toplam istek sayısı


def durum_mesaji(kod):
    """HTTP durum kodunu anlaşılır bir mesaja çevirir."""
    if kod == 200:
        return "Başarılı: veri alındı."
    if kod == 400:
        return "Hatalı istek: parametreleri kontrol edin."
    if kod == 404:
        return "Bulunamadı: adres yanlış."
    if kod == 429:
        return "Çok fazla istek gönderildi: biraz bekleyin."
    if 500 <= kod <= 599:
        return "Sunucu hatası: sorun karşı tarafta."
    return f"Beklenmeyen durum kodu: {kod}"


def istek_at(adres, parametreler=None, zaman_asimi=ZAMAN_ASIMI):
    """İsteği gönderir; geçici hatalarda tekrar dener. Sonucu sözlük olarak döndürür."""
    global istek_sayaci

    for deneme in range(1, DENEME_SAYISI + 1):
        istek_sayaci += 1
        sonuc = {"kod": None, "deneme": deneme, "mesaj": "", "veri": None}

        try:
            cevap = requests.get(adres, params=parametreler, timeout=zaman_asimi)
        except requests.exceptions.Timeout:
            sonuc["mesaj"] = "Zaman aşımı: sunucu süresinde cevap vermedi."
            tekrar_dene = True
        except requests.exceptions.ConnectionError:
            sonuc["mesaj"] = "Bağlantı hatası: internetinizi kontrol edin."
            tekrar_dene = True
        else:
            sonuc["kod"] = cevap.status_code
            sonuc["mesaj"] = durum_mesaji(cevap.status_code)
            if cevap.status_code == 200:
                sonuc["veri"] = cevap.json()
            # 429 ve 5xx geçici olabilir; 400 ve 404 tekrar denemekle düzelmez
            tekrar_dene = cevap.status_code == 429 or cevap.status_code >= 500

        print(f"  Deneme {deneme}: kod={sonuc['kod']} | {sonuc['mesaj']}")

        if not tekrar_dene:
            break
        if deneme < DENEME_SAYISI:
            time.sleep(BEKLEME)

    return sonuc


def csv_kaydet(veri, dosya):
    """JSON içindeki saatlik verileri CSV dosyasına yazar, satır sayısını döndürür."""
    saatlik = veri["hourly"]
    satirlar = list(zip(saatlik["time"],
                        saatlik["temperature_2m"],
                        saatlik["relative_humidity_2m"]))

    # utf-8-sig: Türkçe karakterler Excel'de de doğru görünsün
    with open(dosya, "w", newline="", encoding="utf-8-sig") as f:
        yazici = csv.writer(f)
        yazici.writerow(["zaman", "sicaklik_c", "nem_yuzde"])
        yazici.writerows(satirlar)
    return len(satirlar)


def ozet_kaydet(veri, dosya):
    """En düşük, en yüksek ve ortalama sıcaklığı Markdown tablosu olarak yazar."""
    sicakliklar = [s for s in veri["hourly"]["temperature_2m"] if s is not None]
    ortalama = sum(sicakliklar) / len(sicakliklar)
    tablo = (
        f"| Şehir | Kayıt | En düşük (°C) | En yüksek (°C) | Ortalama (°C) |\n"
        f"|---|---|---|---|---|\n"
        f"| {SEHIR} | {len(sicakliklar)} | {min(sicakliklar)} | "
        f"{max(sicakliklar)} | {ortalama:.1f} |\n"
    )
    dosya.write_text(tablo, encoding="utf-8")


def hata_senaryolari(parametreler):
    """Bilerek hata üretir ve her senaryonun sonucunu liste olarak döndürür."""
    hatali_parametreler = {**parametreler, "latitude": 999}  # enlem en fazla 90 olabilir

    senaryolar = [
        ("Yanlış adres (404)", YANLIS_ADRES, None, ZAMAN_ASIMI),
        ("Hatalı parametre (400)", API_ADRESI, hatali_parametreler, ZAMAN_ASIMI),
        ("Çok fazla istek (429)", f"{TEST_ADRESI}/429", None, ZAMAN_ASIMI),
        ("Sunucu hatası (503)", f"{TEST_ADRESI}/503", None, ZAMAN_ASIMI),
        ("Zaman aşımı", API_ADRESI, parametreler, 0.001),
    ]

    kayitlar = []
    for ad, adres, parametre, sure in senaryolar:
        print(f"\nSenaryo: {ad}")
        sonuc = istek_at(adres, parametre, sure)
        kayitlar.append({
            "senaryo": ad,
            "adres": adres,
            "durum_kodu": sonuc["kod"],
            "deneme_sayisi": sonuc["deneme"],
            "mesaj": sonuc["mesaj"],
        })
    return kayitlar


def main():
    CIKTI_KLASORU.mkdir(exist_ok=True)
    parametreler = {
        "latitude": ENLEM,
        "longitude": BOYLAM,
        "hourly": "temperature_2m,relative_humidity_2m",
        "timezone": "Europe/Istanbul",
        "forecast_days": 3,
    }

    print(f"{SEHIR} için hava durumu alınıyor...")
    sonuc = istek_at(API_ADRESI, parametreler)
    if sonuc["veri"] is not None:
        adet = csv_kaydet(sonuc["veri"], CIKTI_KLASORU / "hava_durumu.csv")
        ozet_kaydet(sonuc["veri"], CIKTI_KLASORU / "ozet.md")
        print(f"  {adet} satır hava_durumu.csv dosyasına yazıldı.")
    else:
        print("  Veri alınamadı, CSV oluşturulmadı.")

    kayitlar = hata_senaryolari(parametreler)
    rapor = {
        "calisma_zamani": datetime.now().isoformat(timespec="seconds"),
        "toplam_istek": istek_sayaci,
        "senaryolar": kayitlar,
    }
    with open(CIKTI_KLASORU / "hata_kaydi.json", "w", encoding="utf-8") as f:
        json.dump(rapor, f, ensure_ascii=False, indent=2)

    print(f"\nBitti. Toplam istek sayısı: {istek_sayaci}")


if __name__ == "__main__":
    main()
