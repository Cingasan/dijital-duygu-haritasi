import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats

# Sayfa ayarları
st.set_page_config(
    page_title="İstanbul Dijital Duygu Haritası",
    page_icon="🌦️",
    layout="wide"
)

# Veriyi önbelleğe alarak hızlı yükleme
@st.cache_data
def veri_yukle():
    df = pd.read_csv("data/processed/istanbul_duygu_1yil.csv")
    df["tarih"] = pd.to_datetime(df["tarih"])
    df["negatif_mi"] = df["duygu_etiketi"].isin(["negative", "very negative"]).astype(int)
    df["sicaklik_bandi"] = pd.cut(
        df["ort_sicaklik"],
        bins=[-20, 10, 22, 50],
        labels=["Soğuk (<10°C)", "Ilık (10-22°C)", "Sıcak (>22°C)"]
    )
    df["yagis_sinifi"] = pd.cut(
        df["yagis_mm"],
        bins=[-0.1, 0.9, 10.0, 200],
        labels=["Yağışsız (<1mm)", "Hafif/Orta (1-10mm)", "Şiddetli (>10mm)"]
    )
    return df

df = veri_yukle()

# --- BAŞLIK ---
st.title("🌦️ İstanbul Dijital Duygu Haritası")
st.caption("r/istanbul 1 yıllık gönderileri (6.630 gönderi) ve Open-Meteo hava durumu verileriyle şehir ruh hali analizi")

# --- SOL MENÜ (FİLTRELER) ---
st.sidebar.header("🔎 Filtreler")

min_tarih = df["tarih"].min().date()
max_tarih = df["tarih"].max().date()
tarih_araligi = st.sidebar.date_input(
    "Tarih Aralığı",
    value=(min_tarih, max_tarih),
    min_value=min_tarih,
    max_value=max_tarih
)

hava_secimi = st.sidebar.radio(
    "Yağış Durumu",
    options=["Tümü", "Yağmurlu", "Yağışsız"]
)

min_sic, max_sic = float(df["ort_sicaklik"].min()), float(df["ort_sicaklik"].max())
sicaklik_araligi = st.sidebar.slider(
    "Ortalama Sıcaklık (°C)",
    min_value=round(min_sic, 1),
    max_value=round(max_sic, 1),
    value=(round(min_sic, 1), round(max_sic, 1))
)

# Filtreleme işlemi
if len(tarih_araligi) == 2:
    bas_t, bit_t = tarih_araligi
    filtreli = df[(df["tarih"].dt.date >= bas_t) & (df["tarih"].dt.date <= bit_t)]
else:
    filtreli = df.copy()

if hava_secimi != "Tümü":
    filtreli = filtreli[filtreli["yagmurlu_mu"] == hava_secimi]

filtreli = filtreli[
    (filtreli["ort_sicaklik"] >= sicaklik_araligi[0]) &
    (filtreli["ort_sicaklik"] <= sicaklik_araligi[1])
]

if filtreli.empty:
    st.warning("Seçilen filtrelere uygun gönderi bulunamadı. Lütfen sol menüden filtreleri genişletin.")
    st.stop()

# --- 1. BÖLÜM: ÖZET METRİK KARTLARI ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Toplam Gönderi", f"{len(filtreli):,}")
col2.metric("Ortalama Duygu Skoru", f"{filtreli['duygu_skoru'].mean():+.3f}")
col3.metric("Negatif Gönderi Oranı", f"%{filtreli['negatif_mi'].mean() * 100:.1f}")
col4.metric("Ortalama Sıcaklık", f"{filtreli['ort_sicaklik'].mean():.1f} °C")

st.divider()

# --- 2. BÖLÜM: ZAMAN SERİSİ GRAFİĞİ ---
st.subheader("📈 Günlük Duygu Trendi ve 14 Günlük Hareketli Ortalama")

gunluk = filtreli.groupby("tarih", as_index=False).agg(
    ort_duygu=("duygu_skoru", "mean"),
    gonderi_sayisi=("duygu_skoru", "count"),
    yagis_mm=("yagis_mm", "first"),
    ort_sicaklik=("ort_sicaklik", "first")
).sort_values("tarih")

gunluk["trend_14g"] = gunluk["ort_duygu"].rolling(14, min_periods=3, center=True).mean()

fig_trend = go.Figure()
fig_trend.add_trace(go.Scatter(
    x=gunluk["tarih"], y=gunluk["ort_duygu"],
    mode="lines", name="Günlük Ortalama",
    line=dict(color="rgba(100, 149, 237, 0.35)", width=1.5),
    customdata=gunluk[["gonderi_sayisi", "ort_sicaklik", "yagis_mm"]],
    hovertemplate="<b>%{x|%d %b %Y}</b><br>Duygu: %{y:+.3f}<br>Gönderi: %{customdata[0]}<br>Sıcaklık: %{customdata[1]:.1f}°C<br>Yağış: %{customdata[2]:.1f} mm<extra></extra>"
))
fig_trend.add_trace(go.Scatter(
    x=gunluk["tarih"], y=gunluk["trend_14g"],
    mode="lines", name="14 Günlük Trend",
    line=dict(color="#1d3557", width=3)
))
fig_trend.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.6)
fig_trend.update_layout(height=400, margin=dict(l=20, r=20, t=20, b=20), yaxis_title="Duygu Skoru (-1 ile +1)")
st.plotly_chart(fig_trend, use_container_width=True)

# --- 3. BÖLÜM: HAVA DURUMU VE HAFTA GÜNÜ KIRILIMLARI ---
c_sol, c_orta, c_sag = st.columns(3)

with c_sol:
    st.subheader("🌡️ Sıcaklık ve Negatiflik")
    sic_ozet = filtreli.groupby("sicaklik_bandi", observed=False)["negatif_mi"].mean().mul(100).reset_index()
    fig_sic = px.bar(
        sic_ozet, x="sicaklik_bandi", y="negatif_mi",
        color="sicaklik_bandi",
        color_discrete_sequence=["#457b9d", "#2a9d8f", "#e76f51"],
        labels={"sicaklik_bandi": "", "negatif_mi": "Negatif Oran (%)"}
    )
    fig_sic.update_layout(showlegend=False, height=320, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig_sic, use_container_width=True)

with c_orta:
    st.subheader("🌧️ Yağış Şiddeti ve Negatiflik")
    yag_ozet = filtreli.groupby("yagis_sinifi", observed=False)["negatif_mi"].mean().mul(100).reset_index()
    fig_yag = px.bar(
        yag_ozet, x="yagis_sinifi", y="negatif_mi",
        color="yagis_sinifi",
        color_discrete_sequence=["#f4a261", "#4ea8de", "#1d3557"],
        labels={"yagis_sinifi": "", "negatif_mi": "Negatif Oran (%)"}
    )
    fig_yag.update_layout(showlegend=False, height=320, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig_yag, use_container_width=True)

with c_sag:
    st.subheader("📅 Haftanın Günleri")
    gun_sirasi = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    gun_tr = {"Monday": "Pzt", "Tuesday": "Sal", "Wednesday": "Çar", "Thursday": "Per",
              "Friday": "Cum", "Saturday": "Cmt", "Sunday": "Paz"}
    gun_ozet = filtreli.groupby("hafta_gunu")["duygu_skoru"].mean().reindex(gun_sirasi).reset_index()
    gun_ozet["gun"] = gun_ozet["hafta_gunu"].map(gun_tr)
    gun_ozet["renk"] = gun_ozet["duygu_skoru"].apply(lambda x: "Pozitif" if x >= 0 else "Negatif")

    fig_gun = px.bar(
        gun_ozet, x="gun", y="duygu_skoru", color="renk",
        color_discrete_map={"Pozitif": "#2a9d8f", "Negatif": "#e76f51"},
        labels={"gun": "", "duygu_skoru": "Ort. Duygu"}
    )
    fig_gun.add_hline(y=0, line_dash="dash", line_color="gray", opacity=0.6)
    fig_gun.update_layout(showlegend=False, height=320, margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig_gun, use_container_width=True)

# --- 4. BÖLÜM: CANLI İSTATİSTİKSEL TEST ---
st.divider()
st.subheader("🧪 Canlı Hipotez Testi (Seçili Tarih Aralığı)")

yagmurlu_g = filtreli[filtreli["yagmurlu_mu"] == "Yağmurlu"]["duygu_skoru"]
yagissiz_g = filtreli[filtreli["yagmurlu_mu"] == "Yağışsız"]["duygu_skoru"]

if len(yagmurlu_g) >= 10 and len(yagissiz_g) >= 10:
    u_stat, p_val = stats.mannwhitneyu(yagmurlu_g, yagissiz_g, alternative="two-sided")
    if p_val < 0.05:
        st.success(f"Mann-Whitney U Testi: Yağmurlu ({len(yagmurlu_g)} gönderi) ve yağışsız ({len(yagissiz_g)} gönderi) günler arasında istatistiksel olarak **anlamlı fark var** (p = {p_val:.4f}).")
    else:
        st.info(f"Mann-Whitney U Testi: Yağmurlu ({len(yagmurlu_g)} gönderi) ve yağışsız ({len(yagissiz_g)} gönderi) günler arasında tek başına istatistiksel olarak anlamlı fark bulunmadı (p = {p_val:.4f}).")
else:
    st.warning("Canlı hipotez testi için her iki grupta da (Yağmurlu/Yağışsız) en az 10 gönderi bulunmalıdır.")

# --- 5. BÖLÜM: GÜN VE OLAY İNCELEYİCİ ---
st.divider()
st.subheader("🔍 Olay ve Gün İnceleyici (O Gün Şehirde Ne Konuşuldu?)")

mevcut_gunler = sorted(filtreli["tarih"].dt.date.unique(), reverse=True)
varsayilan_gun = pd.to_datetime("2026-06-01").date()
varsayilan_index = mevcut_gunler.index(varsayilan_gun) if varsayilan_gun in mevcut_gunler else 0

secilen_gun = st.selectbox("İncelemek istediğiniz günü seçin:", mevcut_gunler, index=varsayilan_index)
gun_df = filtreli[filtreli["tarih"].dt.date == secilen_gun].sort_values("duygu_skoru")

g_col1, g_col2, g_col3 = st.columns(3)
g_col1.metric("O Günkü Gönderi", len(gun_df))
g_col2.metric("O Günkü Ortalama Duygu", f"{gun_df['duygu_skoru'].mean():+.3f}")
g_col3.metric("Hava Durumu", f"{gun_df['ort_sicaklik'].iloc[0]:.1f}°C | {gun_df['yagis_mm'].iloc[0]:.1f} mm yağış")

tab_neg, tab_poz = st.tabs(["😠 En Olumsuz Gönderiler", "😊 En Olumlu Gönderiler"])

with tab_neg:
    st.dataframe(
        gun_df[["duygu_skoru", "duygu_etiketi", "baslik", "skor", "yorum_sayisi"]].head(10),
        use_container_width=True,
        hide_index=True
    )

with tab_poz:
    st.dataframe(
        gun_df[["duygu_skoru", "duygu_etiketi", "baslik", "skor", "yorum_sayisi"]].tail(10).sort_values("duygu_skoru", ascending=False),
        use_container_width=True,
        hide_index=True
    )