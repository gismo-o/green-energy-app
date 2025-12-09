import streamlit as st
import xgboost as xgb
import plotly.graph_objects as go
import os
from src.feature_engineering import create_live_features 

# SAYFA AYARLARI VE BAŞLIK
st.set_page_config(
    page_title="Green Energy AI", 
    page_icon="🌿", 
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🌿 Türkiye Yeşil Enerji Tahmin Sistemi")
st.markdown("""
Uygulama, fabrikalar ve enerji tüketicileri için en verimli, 
ekonomik ve çevreci üretim saatlerini tahmin eder.
""")

# MODELLERİ YÜKLEME 
@st.cache_resource
def load_models():
    """
    XGBoost modellerini JSON formatından yükler.
    JSON formatı, pickle'a göre daha güvenli ve taşınabilirdir.
    """
    model_path_reg = 'models/green_energy_regressor.json'
    model_path_clf = 'models/green_energy_classifier.json'

    # Dosya kontrolü
    if not os.path.exists(model_path_reg) or not os.path.exists(model_path_clf):
        st.error(" Model dosyaları (.json) bulunamadı! Lütfen 'models' klasörünü kontrol edin.")
        return None, None

    try:
        # 1. Boş model iskeletleri oluştur
        reg = xgb.XGBRegressor()
        clf = xgb.XGBClassifier()
        
        # 2. JSON dosyalarını içlerine yükle
        reg.load_model(model_path_reg)
        clf.load_model(model_path_clf)
        
        return reg, clf
        
    except Exception as e:
        st.error(f" Modeller yüklenirken bir hata oluştu: {e}")
        return None, None

regressor, classifier = load_models()

# Eğer modeller yüklenemediyse uygulamayı durdur
if not regressor or not classifier:
    st.stop()

# ARAYÜZ (SIDEBAR)
with st.sidebar:
    st.header("⚙️ Simülasyon Parametreleri")
    
    st.write("Tahmin yapılacak zaman dilimini seçin:")
    col_s1, col_s2 = st.columns(2)
    with col_s1:
        selected_month = st.number_input("Ay", min_value=1, max_value=12, value=5)
    with col_s2:
        selected_hour = st.number_input("Saat", min_value=0, max_value=23, value=14)
    
    st.markdown("---")
    st.subheader("Geçmiş Şebeke Durumu")
    st.caption("Aşağıdaki değerler EPİAŞ verilerinden otomatik çekilebilir, şu an simülasyon için manuel giriliyor.")
    
    lag_24_input = st.slider("Dün Bu Saatteki Oran (%)", 0, 100, 40) / 100
    lag_168_input = st.slider("Geçen Hafta Bu Saatteki Oran (%)", 0, 100, 38) / 100
    rolling_mean_168_input = st.slider("Son 1 Haftanın Ortalaması (%)", 0, 100, 35) / 100

# TAHMİN SÜRECİ
# Girdileri modelin anlayacağı feature formatına çevir
input_df = create_live_features(selected_hour, selected_month, lag_24_input, lag_168_input, rolling_mean_168_input)

# Tahminleri yap
pred_value = regressor.predict(input_df)[0]
# JSON yüklemesini int'e çeviriyoruz
pred_class = int(classifier.predict(input_df)[0])
pred_prob = float(classifier.predict_proba(input_df)[0][1])

# GÖRSELLEŞTİRME VE SONUÇLAR
st.divider()
st.header(" Tahmin Sonuçları")

col1, col2 = st.columns([0.5, 0.5], gap="large")

with col1:
    # GAUGE CHART (İbre) - Görselleştirme
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = pred_value * 100,
        title = {'text': "Tahmini Yeşil Enerji Oranı (%)", 'font': {'size': 20}},
        delta = {'reference': lag_24_input * 100, 'relative': False, 'valueformat': '.1f'},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "darkblue"},
            'steps' : [
                {'range': [0, 40], 'color': "#ffcccb"},  # Kırmızımsı (Standart)
                {'range': [40, 100], 'color': "#90ee90"} # Yeşilimsi (Fırsat)
            ],
            'threshold' : {'line': {'color': "red", 'width': 4}, 'thickness': 0.75, 'value': 40}
        }))
    fig.update_layout(height=350, margin=dict(l=20, r=20, t=50, b=20))
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Karar Mekanizması")
    
    if pred_class == 1:
        st.success("### FIRSAT! (YEŞİL ENERJİ)")
        st.markdown(f"""
        Model, şu anki koşulların üretim yapmak için **uygun olduğunu** öngörüyor.
        *   **Güven Skoru:** %{pred_prob*100:.0f}
        """)
    else:
        st.warning("### STANDART (KİRLİ ENERJİ)")
        st.markdown(f"""
        Model, şu anki koşulların standart seviyede olduğunu öngörüyor.
        *   **Yeşil Olma İhtimali:** %{pred_prob*100:.0f}
        """)
    
    # Güven çubuğu
    st.write("Modelin Güven Seviyesi:")
    st.progress(int(pred_prob*100))

    # Business Tavsiyesi Kutusu
    st.info(f"""
    **💡 TAVSİYE:** 
    {'Üretim bantlarını tam kapasite çalıştırabilirsiniz. Karbon ayak iziniz düşük olacaktır.' if pred_class == 1 else 'Ağır makineleri beklemeye almanız önerilir. Karbon ayak izinizi düşürmek için daha iyi bir saat bekleyebilirsiniz.'}
    """)