# Türkiye Yeşil Enerji Tahmin Sistemi (Green Energy Forecasting)

## 1. Problem Tanımı ve Kapsam

Enerji yoğun sektörlerde faaliyet gösteren sanayi kuruluşları, hem artan enerji maliyetlerini düşürmek hem de karbon ayak izlerini azaltmak zorundadır. Bu projenin amacı, EPİAŞ'tan alınan 6 yıllık saatlik veriyi kullanarak, bir sonraki günün (Day-Ahead) elektrik şebekesindeki Yenilenebilir Enerji oranını tahmin etmektir. Geliştirilen sistem, bir fabrika yöneticisine **"Üretimi ne zaman artırmalıyım?"** sorusuna veri odaklı bir cevap sunan bir karar destek mekanizmasıdır.

1.  **Tahmin Eder:** Yarınki elektrik üretiminin ne kadarının "Yeşil Kaynaklardan" (Rüzgar, Güneş, Hidro) geleceğini öngörür.
2.  **Karar Verir:** Üretim yapmak için doğru zamanın (Fırsat) olup olmadığını sınıflandırır.
3.  **Servis Eder:** Hem görsel arayüz (Streamlit) hem de API (FastAPI) ile entegrasyon sağlar.

## 2. Sektör, Veri Seti ve Pipeline

- **Sektör:** Enerji, Üretim (Endüstri 4.0)
- **Veri Seti:** EPİAŞ Şeffaflık Platformu'ndan alınan, 2018-2023 arası Türkiye geneli saatlik enerji üretim/tüketim ve fiyat verileri. (Yaklaşık 52,000 satır) -> [Kaggle - Energy Consumption and Pricing Türkiye (2018-2023)](https://www.kaggle.com/datasets/ahmetzamanis/energy-consumption-and-pricing-trkiye-2018-2023)
- **Pipeline:**

  1.  **Veri Temizleme & Hazırlama:** Ham verinin okunması, tarih formatlarının düzeltilmesi, `Renewable_Ratio` hedef değişkeninin oluşturulması.
  2.  **Öznitelik Mühendisliği (Feature Engineering):** Modelin öğrenmesini sağlamak için Lag, Rolling, EWMA, Döngüsel ve Sektöre özgü (Puant Saati) özelliklerin türetilmesi.
  3.  **Modelleme:** Regresyon ve Sınıflandırma için iki ayrı XGBoost modelinin eğitilmesi ve optimize edilmesi.
  4.  **Değerlendirme:** Modellerin MAE, Accuracy, ROC-AUC gibi metriklerle başarısının ölçülmesi.
  5.  **Deployment:** Eğitilen modellerin Streamlit ile interaktif bir web uygulamasına dönüştürülmesi.

## 3. Uygulama Ekran Görüntüleri

Modelin farklı senaryolarda ürettiği tahminler ve karar mekanizması aşağıdadır.

### Arayüz (Streamlit) Senaryoları

|                               ✅ Yeşil Enerji Fırsatı (Fırsat)                                |                                  ⚡ Standart Durum (Kirli Enerji)                                   |
| :-------------------------------------------------------------------------------------------: | :-------------------------------------------------------------------------------------------------: |
| Model, yenilenebilir enerji oranının yüksek olduğu saatlerde **üretim yapılmasını** öneriyor. | Model, oranın düşük olduğu saatlerde **beklenmesini** ve karbon ayak izinin düşürülmesini öneriyor. |
|                                  ![Fırsat](assets/img6.png)                                   |                                    ![Standart](assets/img7.png)                                     |

---

### 2. Backend Servisi (FastAPI)

Model sadece görsel arayüzde değil, diğer yazılımlarla entegre olabilen bir **REST API** üzerinden de hizmet vermektedir. Aşağıda API'nin başarılı JSON yanıtı görülmektedir.

![API Response](assets/img8.png)

---

## 3. Kullanılan Teknolojiler

- **Veri Bilimi:** Python, Pandas, NumPy, Scikit-learn
- **Modelleme:** XGBoost (Regressor & Classifier)
- **API & Backend:** FastAPI, Pydantic
- **Arayüz (Frontend):** Streamlit, Plotly
- **Model Yönetimi:** JSON Model Serialization (Platform Bağımsız)
- **Ortam Yönetimi:** uv

## 4. Proje Metodolojisi, Bulgular ve Teknik Detaylar

### Problem Tanımı ve Yaklaşım

Proje, enerji piyasalarındaki volatiliteyi yönetmek amacıyla, bir sonraki günün (Day-Ahead) yenilenebilir enerji oranını tahmin etmeyi hedefler. Sadece "ne olacak?" sorusuna değil, "ne yapmalı?" sorusuna da cevap veren hibrit bir yapı (Regresyon + Sınıflandırma) kurgulanmıştır.
![Günlük Trend](assets/img1.png)

### Baseline Süreci ve Referans Skoru

Modelin başarısını ölçülebilir kılmak için _"Naive Approach"_ (Yarınki oran, bugünkü oranla aynıdır) benimsenmiştir.

- **Model:** Tek değişkenli (`Lag_24`) Lineer Regresyon.
- **Skor:** **0.0515 MAE**. Bu skor, geliştirdiğimiz gelişmiş modellerin aşması gereken alt limit olarak kabul edilmiştir.

![Model Performansı](assets/img4.png)

### Feature Engineering (Öznitelik Mühendisliği)

Ham veriye sektör bilgisi ve istatistiksel derinlik katılarak modelin öğrenme kapasitesi artırılmıştır:

- **Hafıza:** Modele kısa (`Lag_24`) ve uzun vadeli (`Lag_168`) geçmiş öğretildi.
- **Trend Analizi:** `Rolling_Mean` ve `EWMA_24` (Üstel Ağırlıklı Ortalama) ile anlık gürültüden arındırılmış trendler yakalandı.
- **Döngüsellik:** Saat ve Ay bilgisi `Sin/Cos` dönüşümüyle matematiksel döngülere çevrildi.
- **Sektör Bilgisi:** Elektrik tüketiminin zirve yaptığı akşam saatleri `Is_Peak_Hour` bayrağı ile işaretlendi.

### Validasyon Şeması

Zaman serisi verilerinde sıkça yapılan "geleceği görme" (Data Leakage) hatasını önlemek için standart k-fold yerine **Zamansal Bölme (Temporal Split)** stratejisi uygulandı.

- **Eğitim Seti:** 2018 - 2022 (Modelin öğrendiği geçmiş).
- **Test Seti:** 2023 (Modelin hiç görmediği gelecek).

### Final Pipeline ve Veri Ön İşleme

- **Veri Temizliği:** Sensör hatalarından kaynaklı negatif üretim değerleri düzeltildi.
- **Leakage Önleme:** `wind`, `solar` gibi hedef değişkeni doğrudan oluşturan ham üretim sütunları eğitimden çıkarıldı; model sadece türetilmiş özelliklerle beslendi.
- **Format:** Veri akışı, tip koruması ve hız için **Parquet** formatı üzerinden kurgulandı.

### Final Model Performansı (XGBoost)

Hiperparametre optimizasyonu (`RandomizedSearchCV`) ile yapılandırılan Final XGBoost Regressor modeli:

- **Skor:** **0.0463 MAE** seviyesine inmiştir.
- **Başarı:** Baseline modele kıyasla hata payında **%10.15** oranında net bir iyileştirme sağlanmıştır.
  ![Confusion Matrix ve ROC](assets/img5.png)

### İş Dünyası ile Uyum (Business Alignment)

Sadece teknik bir metrik (MAE) sunmak yerine, fabrika yöneticileri için aksiyon alınabilir bir çıktı üretilmiştir.

- **Sınıflandırma Katmanı:** Regresyon çıktısı, ortalamanın üzerindeki verimlilik noktalarına göre (**%40 Eşiği**) işlenerek **"Fırsat"** veya **"Standart"** kararına dönüştürülmüştür.
- **Güvenilirlik:** Sınıflandırma modelinin "Fırsat" dediği durumlarda doğruluk oranı (Precision) **%84** seviyesindedir.

### Deployment ve MLOps Standartları

Model sadece bir notebook'ta kalmamış, modern yazılım standartlarına göre canlıya alınmıştır:

- **Taşınabilirlik:** Modeller işletim sistemi bağımlılığını (Linux/Windows uyuşmazlığı) ortadan kaldırmak için **JSON** formatında serileştirilmiştir.
- **Çift Arayüz:**
  - **Frontend:** Son kullanıcılar için **Streamlit** ile görsel analiz paneli.
  - **Backend:** Diğer sistemlerle entegrasyon için **FastAPI** ile REST API servisi.
- **İzleme:** Sistem, canlı verilerle beslendiğinde Data Drift (Veri Kayması) ve model performans düşüşlerine karşı izlenebilir bir mimaride tasarlanmıştır.

---

## 5. Proje Dizin Yapısı

```text
green-energy-app/
├── assets/                 # Proje görselleri
├── data/                   # Veri setleri (ham .csv ve işlenmiş .parquet dosyaları)
├── docs/                   # Proje ile ilgili ek dokümanlar
├── models/                 # Eğitilmiş ve optimize edilmiş modeller (.json)
├── notebooks/              # Model geliştirme süreci (Jupyter Notebooks)
│   ├── 01_EDA_and_Preprocessing.ipynb
│   ├── 02_Feature_Engineering.ipynb
│   ├── 03_Baseline_Model.ipynb
│   ├── 04_Model_Training.ipynb
│   ├── 05_Model_Optimization.ipynb
│   └── 06_Final_Evaluation.ipynb
├── src/                    # Kaynak kodlar ve yardımcı modüller
│   ├── __init__.py
│   └── feature_engineering.py
├── api.py                  # FastAPI backend (REST API)
├── app.py                  # Streamlit frontend
├── requirements.txt        # Gerekli Python kütüphaneleri
└── README.md               # Proje dokümantasyonu
```

---

## 6. Kurulum ve Çalıştırma

Projeyi lokalinizde çalıştırmak için:

1.  **Repoyu Klonlayın:**

    ```bash
    git clone https://github.com/gismo-o/green-energy-app.git
    cd green-energy-app
    ```

2.  **Sanal Ortamı Kurun (uv ile):**

    ```bash
    uv venv
    # Windows: .venv\Scripts\activate
    # Mac/Linux: source .venv/bin/activate
    ```

3.  **Kütüphaneleri Yükleyin:**

    ```bash
    uv pip install -r requirements.txt
    ```

4.  **Uygulamayı Başlatın:**
    - **Arayüz:** `streamlit run app.py`
    - **API:** `uvicorn api:app --reload`

---

## 7. DEMO

**[Uygulamaya Gitmek İçin Tıklayın](https://tr-green-energy-ai.streamlit.app/)**
