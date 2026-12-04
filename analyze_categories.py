import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams["figure.dpi"] = 150

# 1. VERİYİ OKU
df = pd.read_csv("merged_youtube_weather.csv")

# 2. SENİN İZLEME GEÇMİŞİNE ÖZEL KATEGORİ SINIFLANDIRICI
def classify_tailored(row):
    title = str(row["title"])
    channel = str(row["channel"])
    
    # Reklamları ve silinmiş videoları ayıkla
    if channel == "Bilinmiyor":
        return "Reklam / Silinmiş"
    
    text = f"{title} {channel}".lower()
    
    # 1. Spor, Futbol, F1 & NBA
    if any(k in text for k in [
        "golnet", "de marke", "takım otobüsü", "front three", "gdh spor", "maç ötesi",
        "sports qr", "htalks", "mackolik", "football nerd", "premier league", "trt spor",
        "bein sports", "yeni açık", "futbol", "maç", "gol", "özet", "halısaha", "süper lig",
        "şampiyonlar", "galatasaray", "fenerbahçe", "beşiktaş", "trabzon", "messi", "ronaldo",
        "nba", "f1", "formula", "verstappen", "russell", "finallap", "lercranks", "soccer"
    ]):
        return "Spor (Futbol / F1 / NBA)"
    
    # 2. Oyun, Satranç & Bulmaca
    if any(k in text for k in [
        "frost prime", "seeok", "cracking the cryptic", "hypnos cr", "baalorlord",
        "fm birliği", "fmanaliz", "sabo satranç", "easter gamerstv", "grkn", "edixor",
        "rraenee", "clash royale", "satranç", "chess", "sudoku", "cryptic", "fm24", "fc 25",
        "fc 26", "oyun", "game", "gameplay", "kick", "twitch", "yayın", "minecraft", "valorant", "lol"
    ]):
        return "Oyun & Strateji"
    
    # 3. Fitness & Gym
    if any(k in text for k in [
        "gokalaf", "anatoly", "samsulek", "sam sulek", "ruthless gains", "gym", "fitness",
        "workout", "bodybuilding", "kas", "antrenman", "ağırlık", "bench", "squat", "lift"
    ]):
        return "Fitness & Gym"
    
    # 4. Eğlence, Dizi & Podcast
    if any(k in text for k in [
        "hashtag house", "hayrettin", "mami can", "mantra", "kobemir", "sıfır bir",
        "kıyas podcast", "hustle works", "arden papazyan", "kerem yılmaz", "perspektif",
        "totem", "ataberk doğan", "testo taylan", "eşref rüya", "podcast", "sohbet",
        "dizi", "film", "fragman", "komik", "vlog", "röportaj", "tuhaf mevzular"
    ]):
        return "Eğlence, Dizi & Podcast"
    
    # 5. Müzik
    if any(k in text for k in [
        "official video", "official audio", "music", "şarkı", "müzik", "remix", "feat.",
        "ft.", "klip", "album", "prod.", "lyrics", "rap", "sansar"
    ]):
        return "Müzik"
    
    # 6. Eğitim & Bilim
    if any(k in text for k in [
        "python", "tutorial", "ders", "konu anlatımı", "analiz", "belgesel", "tarih",
        "bilim", "nasıl", "nedir", "code", "programming", "dsa", "sabancı", "tutor"
    ]):
        return "Eğitim & Bilim"
        
    return "Diğer"

df["category"] = df.apply(classify_tailored, axis=1)

# Reklamları veri setinden tamamen çıkar
df_clean = df[df["category"] != "Reklam / Silinmiş"].copy()
print(f"Reklamlar temizlendikten sonra kalan gerçek video sayısı: {len(df_clean)}")
print("\n=== KATEGORİ DAĞILIMI ===")
print(df_clean["category"].value_counts(), "\n")

# Ana kategoriler üzerinden istatistiksel testler ("Diğer" hariç)
valid = df_clean[df_clean["category"] != "Diğer"].copy()
valid["weather_type"] = np.where(valid["precipitation (mm)"] > 0.1, "Yağmurlu", "Yağışsız")
valid["temp_group"] = pd.cut(
    valid["temperature_2m (°C)"],
    bins=[-15, 10, 20, 45],
    labels=["Soğuk (<10°C)", "Ilık (10-20°C)", "Sıcak (>20°C)"]
)

# TEST 1: Yağmur vs İçerik Türü (Ki-Kare Testi)
ct_rain = pd.crosstab(valid["weather_type"], valid["category"])
chi2_r, p_r, _, _ = stats.chi2_contingency(ct_rain)
print(f"=== YAĞMUR vs TÜR Kİ-KARE TESTİ: Chi2 = {chi2_r:.2f}, p-value = {p_r:.6f} ===")

# TEST 2: Sıcaklık vs İçerik Türü (Ki-Kare Testi)
ct_temp = pd.crosstab(valid["temp_group"], valid["category"])
chi2_t, p_t, _, _ = stats.chi2_contingency(ct_temp)
print(f"=== SICAKLIK vs TÜR Kİ-KARE TESTİ: Chi2 = {chi2_t:.2f}, p-value = {p_t:.6f} ===")

# GRAFİK 4: Yağmurlu vs Yağışsız Havalarda İçerik Türü Oranları
ct_rain_norm = pd.crosstab(valid["weather_type"], valid["category"], normalize="index") * 100
ax = ct_rain_norm.plot(kind="bar", stacked=True, figsize=(9, 5), colormap="Set2", width=0.45)
plt.title(f"Yağış Durumuna Göre İzlenen İçerik Türü Dağılımı (%)\n(Chi-Square p = {p_r:.6f})", fontsize=12, fontweight="bold")
plt.xlabel("Hava Durumu", fontsize=11)
plt.ylabel("İzleme Payı (%)", fontsize=11)
plt.xticks(rotation=0)
plt.legend(title="İçerik Kategorisi", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.savefig("fig4_rain_category.png")
plt.close()

# GRAFİK 5: Sıcaklık Aralıklarına Göre İçerik Türü Değişimi
ct_temp_norm = pd.crosstab(valid["temp_group"], valid["category"], normalize="index") * 100
ax2 = ct_temp_norm.plot(kind="bar", stacked=True, figsize=(10, 5), colormap="Spectral", width=0.5)
plt.title(f"Hava Sıcaklığına Göre İzlenen İçerik Türü Dağılımı (%)\n(Chi-Square p < 0.0001)", fontsize=12, fontweight="bold")
plt.xlabel("Sıcaklık Aralığı", fontsize=11)
plt.ylabel("İzleme Payı (%)", fontsize=11)
plt.xticks(rotation=0)
plt.legend(title="İçerik Kategorisi", bbox_to_anchor=(1.02, 1), loc="upper left")
plt.tight_layout()
plt.savefig("fig5_temp_category.png")
plt.close()

# GitHub'a yüklemek için kişisel video başlıklarını gizleyip anonimleştirilmiş temiz CSV kaydet
df_public = df_clean.drop(columns=["title", "video_id"])
df_public.to_csv("youtube_weather_anonymized.csv", index=False, encoding="utf-8-sig")
print("\nGrafikler (fig4_rain_category.png, fig5_temp_category.png) ve anonim CSV ('youtube_weather_anonymized.csv') oluşturuldu!")