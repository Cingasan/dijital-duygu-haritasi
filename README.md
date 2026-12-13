# 🌦️ İstanbul Dijital Duygu Haritası

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://dijital-duygu-haritasi-c2cmsagd935tacm58sujj8.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![NLP](https://img.shields.io/badge/NLP-DistilBERT%20Multilingual-orange.svg)
![Plotly](https://img.shields.io/badge/Visualization-Plotly%20%26%20Streamlit-brightgreen.svg)

**Canlı Dashboard:** [https://dijital-duygu-haritasi-c2cmsagd935tacm58sujj8.streamlit.app/](https://dijital-duygu-haritasi-c2cmsagd935tacm58sujj8.streamlit.app/)

Bu proje, **6.630** sosyal medya gönderisi (`r/istanbul`) ile **Open-Meteo** günlük meteoroloji verilerini birleştirerek, 1 yıllık süreçte (**12 Aralık 2025 – 12 Aralık 2026**) hava durumu ve şehir olaylarının toplumsal ruh hali üzerindeki etkisini doğal dil işleme (NLP) ve istatistiksel yöntemlerle analiz eder.

---

## 🎯 Araştırma Sorusu
*"Yağmurlu, güneşli veya aşırı sıcak günlerde bir şehrin dijital ruh hali istatistiksel olarak anlamlı biçimde değişiyor mu, yoksa duygu kırılmalarını asıl tetikleyen şey gündelik olaylar mı?"*

---

## 📊 Temel Bulgular

6.630 gönderilik veri setinde etiket dağılımı **%70.3 Nötr**, **%12.5 Negatif**, **%8.8 Pozitif**, **%4.4 Çok Negatif** ve **%4.0 Çok Pozitif** olarak gerçekleşti. İstatistiksel testler ve regresyon modelleri dört temel örüntü ortaya koydu:

* **İstanbul'u Yağmurdan Çok Sıcaklık Geriyor:** Mevsim ve hafta günü sabit tutularak kurulan Çoklu Doğrusal Regresyon (OLS) modelinde yağış miktarı (`p = 0.447`) ve güneşlenme süresi (`p = 0.707`) anlamlı bulunmazken, ortalama sıcaklık duygu skoru üzerinde negatif yönlü ve anlamlılık sınırında etki gösterdi (`coef = -0.0020`, `p = 0.050`). Soğuk günlerde (`<10°C`) **%15.3** olan negatif gönderi oranı, sıcak günlerde (`>22°C`) **%17.8**'e yükseldi; yılın en olumsuz ortalamaya sahip ayları **Haziran** ve **Ağustos** oldu.
* **Yağışta Eşik Etkisi (Sağanak Etkisi):** Günleri yalnızca "Yağmurlu / Yağışsız" olarak ikiye ayırdığımızda istatistiksel olarak anlamlı bir fark görülmedi (`Mann-Whitney U = 5.261.751,5`, `p = 0.0821`). Ancak yağış şiddetine göre ayrıştırıldığında, hafif/orta yağışta (`1–10 mm`) negatiflik oranı en düşük seviyede (`~%16.1`) kalırken, **şiddetli sağanaklarda (`>10 mm`)** negatif gönderi oranı **%17.8** ile zirveye çıktı.
* **Haftalık Duygu Döngüsü:** 52 haftalık ortalamada haftanın diğer 6 günü negatif bölgede kalırken, ortalama duygu skoru pozitif bölgeye geçen tek gün **Cuma** oldu.
* **Olay Kaynaklı Keskin Kırılmalar:** 14 günlük hareketli ortalama yıl boyu dar bir bantta seyrederken, **20 Aralık 2025 (-0.22)**, **1 Haziran 2026 (-0.20)** ve **30 Haziran 2026 (-0.19)** tarihlerinde şehir gündemine bağlı sert düşüşler tespit edildi.

---

## 🖥️ Canlı Dashboard Özellikleri

Yayındaki [Streamlit arayüzü](https://dijital-duygu-haritasi-c2cmsagd935tacm58sujj8.streamlit.app/) üzerinde şu analizler etkileşimli olarak yapılabilir:

* **Dinamik Filtreleme:** Tarih aralığı, yağış durumu
