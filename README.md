# 🌦️📺 How Does Weather Affect YouTube Viewing Behavior?
**An Empirical Analysis of Personal Watch History & Local Weather Conditions in Tuzla, Istanbul**

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20Analysis-150458?logo=pandas&logoColor=white)
![SciPy](https://img.shields.io/badge/SciPy-Hypothesis%20Testing-8CAAE6?logo=scipy&logoColor=white)
![Seaborn](https://img.shields.io/badge/Seaborn-Visualization-4C72B0)

## 📌 Project Overview
Does rainy or cold weather push us toward binge-watching podcasts and entertainment, while sunny days shift our digital habits toward strategic gaming or sports? 

This project investigates the statistical relationship between local meteorological conditions at **Sabancı University (Tuzla, Istanbul)** and personal YouTube content consumption across **31,842 watch records**. By merging timestamped Google Takeout watch logs with hourly historical weather data, this study tests whether ambient temperature and precipitation significantly influence both **viewing volume** and **content category preferences**.

---

## 📂 Data Sources & Privacy Compliance
1. **YouTube Watch History (`Google Takeout`)**
   - **Raw Records:** 44,926 total watch events parsed from `watch-history.html`.
   - **Merged Records:** 31,842 timestamp-aligned entries matched with hourly meteorological records.
   - **Data Cleaning & Privacy:** 6,388 advertisement entries and deleted video links (`channel == "Bilinmiyor"`) were filtered out. To protect personal privacy in a public repository, individual video titles and video IDs were stripped, producing a fully anonymized public dataset (`youtube_weather_anonymized.csv`).
2. **Historical Weather Data (`Open-Meteo API`)**
   - **Location:** Sabancı University Campus, Tuzla (`40.8923° N, 29.3786° E`, `GMT+3`).
   - **Variables:** Hourly temperature (`°C`), apparent temperature (`°C`), precipitation (`mm`), cloud cover (`%`), wind speed (`km/h`), and WMO weather codes.

---

## ⚙️ Methodology & Pipeline

```text
[watch-history.html] ──(BeautifulSoup ETL)──┐
                                            ├──► [Hourly Timestamp Merge] ──► [Ad Filtering & NLP Categorization] ──► [Statistical Tests & Visuals]
[open-meteo.csv] ──────(Pandas Cleaning)────┘
```

1. **ETL & Temporal Alignment (`prepare_data.py`):** Parsed raw HTML watch cards using `BeautifulSoup` and `lxml`, converted localized timestamps to `datetime` objects, and floored timestamps to the nearest hour (`hour_key`) for an inner join with Open-Meteo hourly observations.
2. **Domain-Specific Content Classification (`analyze_categories.py`):** Built a tailored rule-based classifier mapping channel names and title keywords into 6 core behavioral categories:
   - *Sports (Football / F1 / NBA)*
   - *Gaming & Strategy (Chess / Clash Royale / Football Manager)*
   - *Entertainment, Series & Podcasts*
   - *Fitness & Gym*
   - *Music*
   - *Education & Science*
3. **Hypothesis Testing (`analyze_data.py` & `analyze_categories.py`):**
   - **Mann-Whitney U Test:** Evaluated daily viewing volume differences between rainy days (`precipitation > 0.5 mm`) and dry days.
   - **Spearman Rank Correlation:** Measured monotonic relationships between daily mean temperature and video watch counts.
   - **Chi-Square ($\chi^2$) Test of Independence:** Tested whether content category distributions shift significantly across precipitation states and temperature regimes (`<10°C`, `10–20°C`, `>20°C`).

---

## 📊 Key Findings & Visualizations

### 1. Precipitation Shifts Content Preferences ($\chi^2 = 35.38, p = 0.000001$)
While total daily video counts remain relatively stable across weather states, **what** is watched changes significantly when it rains ($p < 0.001$):
- **Entertainment & Podcasts Surge:** During rainy hours, the share of *Entertainment, Series & Podcasts* jumps from **12.92%** to **16.56%** (+28% relative increase).
- **Fitness Content Drops:** *Fitness & Gym* viewership declines from **7.22%** on dry days to **4.88%** during rainy weather.

![Rain vs Category Distribution](fig4_rain_category.png)

---

### 2. Temperature Regimes Drive Strategic vs. Passive Viewing ($\chi^2 = 227.26, p < 0.0001$)
Segmenting watch history by ambient temperature reveals strong behavioral shifts ($p < 0.0001$):
- **Cold Weather (`<10°C`):** Passive comfort viewing peaks, with *Entertainment, Series & Podcasts* reaching **16.89%** of all categorized views (compared to **10.21%** in mild `10–20°C` weather).
- **Warm Weather (`>20°C`):** Interactive and competitive content takes over—*Gaming & Strategy* climbs from **19.82%** (cold) to **25.11%** (warm), while *Education & Science* nearly doubles from **2.88%** to **5.06%**.

![Temperature vs Category Distribution](fig5_temp_category.png)

---

### 3. Daily Volume & Diurnal Viewing Patterns
- **Rainy vs. Dry Volume:** Daily video consumption distributions show high variance driven by academic schedules rather than precipitation alone.
- **Hourly Heatmap:** Peak viewing consistently clusters in late evening hours (`21:00 – 01:00`), with colder temperatures showing slightly extended late-night activity.

| Rainy vs. Dry Volume | Temperature Regression | Hourly Usage Heatmap |
| :---: | :---: | :---: |
| ![Rain vs Dry](fig1_rain_vs_dry.png) | ![Temp Correlation](fig2_temp_correlation.png) | ![Hourly Heatmap](fig3_hourly_temp_heatmap.png) |

---

## 🗂️ Repository Structure

```text
youtube-viewing-behavior-analysis/
├── prepare_data.py                  # HTML parsing & hourly weather merge script
├── analyze_data.py                  # Daily volume EDA, Mann-Whitney U & Spearman tests
├── analyze_categories.py            # Ad filtering, NLP categorization & Chi-Square tests
├── open-meteo-40.95N29.36E149m.csv  # Raw Tuzla hourly weather dataset (Open-Meteo)
├── youtube_weather_anonymized.csv   # Cleaned & anonymized dataset (titles/IDs removed)
├── fig1_rain_vs_dry.png             # Boxplot + stripplot of daily viewing volume
├── fig2_temp_correlation.png        # Regression plot of temperature vs. watch count
├── fig3_hourly_temp_heatmap.png     # Normalized hourly viewing heatmap by temperature
├── fig4_rain_category.png           # Stacked bar chart of category share by rain
├── fig5_temp_category.png           # Stacked bar chart of category share by temperature
└── README.md                        # Project documentation & findings
```

---

## 🚀 How to Reproduce

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/ramazanyucel/youtube-viewing-behavior-analysis.git](https://github.com/ramazanyucel/youtube-viewing-behavior-analysis.git)
   cd youtube-viewing-behavior-analysis
   ```
2. **Install required libraries:**
   ```bash
   pip install pandas numpy matplotlib seaborn scipy beautifulsoup4 lxml
   ```
3. **Run the analysis scripts:**
   *(Note: To reproduce from scratch with your own Google Takeout data, place `watch-history.html` in the root directory first).*
   ```bash
   python prepare_data.py
   python analyze_data.py
   python analyze_categories.py
   ```

---

## ⚠️ Limitations & Future Work
- **Watch Duration vs. Click Count:** Google Takeout HTML logs record video click timestamps rather than exact watch duration; short-form content (`YouTube Shorts`) carries the same row weight as long-form podcasts.
- **Academic Calendar Confounders:** Exam periods and semester breaks at Sabancı University likely act as latent variables alongside seasonal weather shifts.
- **Future Work:** Integrating the **YouTube Data API v3** to fetch exact video durations (`contentDetails.duration`) and training a TF-IDF / embedding classifier to reduce the `"Diğer"` (Other) category share.
