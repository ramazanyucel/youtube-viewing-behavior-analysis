import re
import pandas as pd
from bs4 import BeautifulSoup

# 1. YOUTUBE HTML DOSYASINI OKUMA
print("YouTube geçmişi okunuyor (46 MB olduğu için 15-30 saniye sürebilir)...")
with open("izleme geçmişi.html", "r", encoding="utf-8") as f:
    soup = BeautifulSoup(f, "lxml")

# Türkçe ay isimlerini sayıya çevirme sözlüğü
aylar = {
    "Oca": "01", "Şub": "02", "Mar": "03", "Nis": "04",
    "May": "05", "Haz": "06", "Tem": "07", "Ağu": "08",
    "Eyl": "09", "Eki": "10", "Kas": "11", "Ara": "12"
}

kayitlar = []
# Google Takeout HTML yapısındaki her bir video kartını bul
bloklar = soup.find_all("div", class_="content-cell mdl-cell mdl-cell--6-col mdl-typography--body-1")

for blok in bloklar:
    linkler = blok.find_all("a")
    # En az 1 link varsa (video linki) ve reklam değilse
    if len(linkler) >= 1 and "watch?v=" in linkler[0].get("href", ""):
        baslik = linkler[0].text.strip()
        video_url = linkler[0]["href"]
        video_id = video_url.split("watch?v=")[-1]
        kanal = linkler[1].text.strip() if len(linkler) > 1 else "Bilinmiyor"
        
        # Tarih metnini çek (Örn: "4 Ara 2026 18:30:12 GMT+03:00")
        metin_parcalari = list(blok.stripped_strings)
        tarih_str = metin_parcalari[-1]
        
        # Tarih formatını yakala ve düzenle
        match = re.search(r"(\d{1,2})\s+([A-Za-zÇĞİÖŞÜçğıöşü]{3})\s+(\d{4})\s+(\d{2}:\d{2}:\d{2})", tarih_str)
        if match:
            gun, ay_str, yil, saat = match.groups()
            ay = aylar.get(ay_str)
            if ay:
                tam_tarih = f"{yil}-{ay}-{gun.zfill(2)} {saat}"
                kayitlar.append({
                    "timestamp": tam_tarih,
                    "video_id": video_id,
                    "title": baslik,
                    "channel": kanal
                })

df_yt = pd.DataFrame(kayitlar)
df_yt["timestamp"] = pd.to_datetime(df_yt["timestamp"])
# Saatlik birleştirme için dakikaları sıfırla (Örn: 18:34:12 -> 18:00:00)
df_yt["hour_key"] = df_yt["timestamp"].dt.floor("h")

print(f"Toplam {len(df_yt)} adet video izleme kaydı ayrıştırıldı!")

# 2. HAVA DURUMU CSV DOSYASINI OKUMA
df_weather = pd.read_csv("open-meteo-40.95N29.36E149m.csv", skiprows=3)

# Sadece saatlik satırları al (içinde 'T' harfi geçenler, örn: 2023-09-01T00:00)
df_weather = df_weather[df_weather["time"].astype(str).str.contains("T", na=False)].copy()
df_weather["time"] = pd.to_datetime(df_weather["time"])

# Saatlik satırlarda boş kalan günlük sütunları temizle
df_weather.dropna(axis=1, how="all", inplace=True)

# 3. İKİ VERİYİ SAAT BAZINDA BİRLEŞTİRME (MERGE)
df_merged = pd.merge(
    df_yt,
    df_weather,
    left_on="hour_key",
    right_on="time",
    how="inner"  # Sadece hava durumu tarih aralığıyla eşleşen izlemeleri tutar
)

# Gereksiz tekrar eden zaman sütununu kaldır ve kaydet
df_merged.drop(columns=["time"], inplace=True)
df_merged.to_csv("merged_youtube_weather.csv", index=False, encoding="utf-8-sig")

print(f"Birleştirme tamamlandı! {len(df_merged)} satırlık temiz veri 'merged_youtube_weather.csv' olarak kaydedildi.")
print(df_merged.head())