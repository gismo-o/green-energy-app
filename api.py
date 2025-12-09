from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import xgboost as xgb 
import pandas as pd
import numpy as np
import os

# Feature Engineering fonksiyonunu import et
try:
    from src.feature_engineering import create_live_features
except ImportError:
    # alternatif import yolu
    from feature_engineering import create_live_features

# API KURULUMU
app = FastAPI(
    title="Green Energy API", 
    description="Yeşil Enerji Tahmin Servisi (XGBoost + FastAPI)",
    version="1.0"
)

# MODELLERİ YÜKLEME 
# Global değişkenler
regressor = None
classifier = None

model_path_reg = 'models/green_energy_regressor.json'
model_path_clf = 'models/green_energy_classifier.json'

# Dosyaların varlığını kontrol et
if os.path.exists(model_path_reg) and os.path.exists(model_path_clf):
    try:
        # Boş model iskeletleri oluştur
        regressor = xgb.XGBRegressor()
        classifier = xgb.XGBClassifier()
        
        # JSON dosyalarını yükle
        regressor.load_model(model_path_reg)
        classifier.load_model(model_path_clf)
        
        print(" Modeller JSON formatından başarıyla yüklendi.")
    except Exception as e:
        print(f" HATA: Modeller yüklenirken bir sorun oluştu: {e}")
else:
    print(f" HATA: Model dosyaları bulunamadı! Lütfen '{model_path_reg}' yolunu kontrol edin.")

# VERİ MODELİ (Girdi Şablonu)
class PredictionRequest(BaseModel):
    hour: int
    month: int
    lag_24: float  # Yüzde olarak (Örn: 45.5)
    lag_168: float
    rolling_168: float

# ENDPOINT (Tahmin Kapısı)
@app.post("/predict")
def predict(request: PredictionRequest):
    # Eğer modeller yüklenemediyse 500 hatası dön
    if regressor is None or classifier is None:
        raise HTTPException(status_code=500, detail="Modeller sunucuda yüklü değil.")

    try:
        # Veriyi hazırla (Gelen yüzdeyi 100'e bölerek 0-1 arasına çekiyoruz)
        input_df = create_live_features(
            request.hour, 
            request.month, 
            request.lag_24 / 100, 
            request.lag_168 / 100, 
            request.rolling_168 / 100
        )
        
        # Tahmin yap
        pred_value = regressor.predict(input_df)[0]
        
        # JSON serileştirme için numpy tiplerini python tiplerine çeviriyoruz (float/int)
        pred_class = int(classifier.predict(input_df)[0])
        pred_prob = float(classifier.predict_proba(input_df)[0][1])
        
        # Cevabı döndür (JSON)
        return {
            "tahmini_oran": round(float(pred_value) * 100, 2),
            "karar": "FIRSAT" if pred_class == 1 else "STANDART",
            "guven_skoru": round(pred_prob * 100, 2),
            "mesaj": "Üretim için uygun zaman." if pred_class == 1 else "Beklemeniz önerilir."
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Tahmin sırasında hata: {str(e)}")

# Ana Sayfa Yönlendirmesi
@app.get("/")
def home():
    return {"message": "Yeşil Enerji API Çalışıyor. Dokümantasyon için /docs adresine gidin."}