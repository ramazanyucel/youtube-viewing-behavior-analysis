import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# Görsel tema ayarları
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.dpi"] = 150

# 1. VERİYİ YÜKLE VE ÖZELLİK TÜRET (FEATURE ENGINEERING)
df = pd.read_csv("merged_youtube_weather.csv")
df["timestamp"] = pd.to_datetime(df["timestamp"])
df["date"] = df["timestamp"].dt.date
df["hour"] = df["timestamp"].dt.hour
df["day_of_week"] = df["timestamp"].dt.day_name()

# Sütun isimlerini kolaylaştırmak için kontrol edelim
temp_col = [c for c in df.columns if "temperature_2m" in c][0]
precip_col = [c for c in df.columns if "precipitation" in c][0]
cloud_col = [c for c in df.columns if "cloud_cover" in c][0]

# Hava durumunu kategorize et: Yağışlı vs Yağışsız
df["is_rainy"] = df[precip_col] > 0.1
df["weather_condition"] = np.where(df["is_rainy"], "Yağmurlu (Rainy)", "Yağışsız (Clear/Cloudy)")

# Günlük bazda toplulaştırma (Her gün kaç video izlendi ve o günün ortalama havası nasıldı?)
daily_df = df.groupby("date").agg(
    video_count=("video_id", "count"),
    mean_temp=(temp_col, "mean"),
    total_precip=(precip_col, "sum"),
    mean_cloud=(cloud_col, "mean")
).reset_index()

daily_df["day_type"] = np.where(daily_df["total_precip"] > 0.5, "Yağmurlu Gün", "Yağışsız Gün")

print("=== TEMEL İSTATİSTİKLER ===")
print(f"Analiz Edilen Toplam Gün: {len(daily_df)}")
print(f"Günlük Ortalama İzlenen Video: {daily_df['video_count'].mean():.2f}")
print(f"Yağmurlu Gün Ortalaması: {daily_df[daily_df['day_type']=='Yağmurlu Gün']['video_count'].mean():.2f} video")
print(f"Yağışsız Gün Ortalaması: {daily_df[daily_df['day_type']=='Yağışsız Gün']['video_count'].mean():.2f} video\n")

# 3. HİPOTEZ TESTLERİ (EXECUTION)
# Hipotez 1: Yağmurlu günlerde izlenen video sayısı yağışsız günlerden farklı mı? (Mann-Whitney U Testi)
rainy_videos = daily_df[daily_df["day_type"] == "Yağmurlu Gün"]["video_count"]
dry_videos = daily_df[daily_df["day_type"] == "Yağışsız Gün"]["video_count"]
stat_mw, p_val_mw = stats.mannwhitneyu(rainy_videos, dry_videos, alternative="two-sided")

print("=== HİPOTEZ TESTİ 1: YAĞIŞ ETKİSİ (Mann-Whitney U) ===")
print(f"U İstatistiği: {stat_mw:.2f} | p-değeri (p-value): {p_val_mw:.5f}")
if p_val_mw < 0.05:
    print("Sonuç: İstatistiksel olarak ANLAMLI fark var (p < 0.05)!\n")
else:
    print("Sonuç: İstatistiksel olarak anlamlı bir fark bulunamadı (p >= 0.05).\n")

# Hipotez 2: Hava sıcaklığı ile günlük video izleme sayısı arasında korelasyon var mı? (Spearman)
corr_temp, p_val_temp = stats.spearmanr(daily_df["mean_temp"], daily_df["video_count"])
print("=== HİPOTEZ TESTİ 2: SICAKLIK KORELASYONU (Spearman) ===")
print(f"Korelasyon Katsayısı (r): {corr_temp:.4f} | p-değeri (p-value): {p_val_temp:.5f}\n")

# 4. GÖRSELLEŞTİRMELER (PRESENTATION İÇİN PNG ÇIKTILARI)

# Grafik 1: Yağmurlu vs Yağışsız Günlerde Video İzleme Dağılımı (Boxplot + Stripplot)
plt.figure(figsize=(8, 5))
sns.boxplot(data=daily_df, x="day_type", y="video_count", palette=["#4C72B0", "#DD8452"], width=0.4, showfliers=False)
sns.stripplot(data=daily_df, x="day_type", y="video_count", color="black", alpha=0.25, jitter=True)
plt.title(f"Hava Durumuna Göre Günlük YouTube İzleme Sayısı\n(Mann-Whitney U p-value = {p_val_mw:.4f})", fontsize=12, fontweight="bold")
plt.xlabel("Hava Durumu", fontsize=11)
plt.ylabel("Günlük İzlenen Video Sayısı", fontsize=11)
plt.tight_layout()
plt.savefig("fig1_rain_vs_dry.png")
plt.close()

# Grafik 2: Sıcaklık ve İzleme Yoğunluğu İlişkisi (Regression Plot)
plt.figure(figsize=(8, 5))
sns.regplot(data=daily_df, x="mean_temp", y="video_count", scatter_kws={"alpha": 0.3, "color": "#2b5c8f"}, line_kws={"color": "#d9534f"})
plt.title(f"Günlük Ortalama Sıcaklık vs. Video İzleme Sayısı\n(Spearman r = {corr_temp:.3f}, p = {p_val_temp:.4f})", fontsize=12, fontweight="bold")
plt.xlabel("Ortalama Sıcaklık (°C)", fontsize=11)
plt.ylabel("Günlük İzlenen Video Sayısı", fontsize=11)
plt.tight_layout()
plt.savefig("fig2_temp_correlation.png")
plt.close()

# Grafik 3: Günün Saatleri ve Bulutluluk/Hava Durumu Isı Haritası (Heatmap)
df["temp_bin"] = pd.cut(df[temp_col], bins=[-10, 5, 15, 25, 45], labels=["Soğuk (<5°C)", "Serin (5-15°C)", "Ilık (15-25°C)", "Sıcak (>25°C)"])
heatmap_data = df.pivot_table(index="temp_bin", columns="hour", values="video_id", aggfunc="count", observed=False)
# Satır bazında normalize et (her sıcaklık aralığındaki saatlik yüzde dağılımı)
heatmap_norm = heatmap_data.div(heatmap_data.sum(axis=1), axis=0) * 100

plt.figure(figsize=(12, 4.5))
sns.heatmap(heatmap_norm, cmap="YlGnBu", annot=False, cbar_kws={"label": "İzleme Payı (%)"})
plt.title("Sıcaklık Aralıklarına Göre Günün Saatlerinde YouTube Kullanım Yoğunluğu (%)", fontsize=12, fontweight="bold")
plt.xlabel("Günün Saati (00:00 - 23:00)", fontsize=11)
plt.ylabel("Hava Sıcaklığı", fontsize=11)
plt.tight_layout()
plt.savefig("fig3_hourly_temp_heatmap.png")
plt.close()

print("3 adet grafik başarıyla kaydedildi: fig1_rain_vs_dry.png, fig2_temp_correlation.png, fig3_hourly_temp_heatmap.png")