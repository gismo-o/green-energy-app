import pandas as pd
import numpy as np

def create_live_features(hour: int, month: int, lag24: float, lag168: float, rolling168: float) -> pd.DataFrame:
    """
    Kullanıcıdan alınan basit girdileri, modelin beklediği karmaşık feature setine dönüştürür.
    Simülasyon olduğu için bazı geçmiş veriler (Lag_48 gibi) varsayımlarla üretilir.
    """
    features = {}
    
    # Zaman ve Döngüsel Özellikler
    features['Hour_Sin'] = np.sin(2 * np.pi * hour / 24)
    features['Hour_Cos'] = np.cos(2 * np.pi * hour / 24)
    features['Month_Sin'] = np.sin(2 * np.pi * month / 12)
    features['Month_Cos'] = np.cos(2 * np.pi * month / 12)
    
    # Sektör Bilgisi
    # Not: Simülasyon olduğu için bugünün haftasonu durumu alınıyor.
    day_of_week = pd.Timestamp.now().dayofweek
    features['Is_Weekend'] = 1 if day_of_week >= 5 else 0
    
    features['Is_Peak_Hour'] = 1 if 17 <= hour <= 22 else 0
    features['Is_Daytime'] = 1 if 6 <= hour <= 19 else 0
    
    # Solar Potansiyel
    month_factor = 1 if month in [6, 7, 8] else 0.5 if month in [4, 5, 9, 10] else 0.2
    features['Solar_Potential'] = features['Is_Daytime'] * month_factor
    
    # İstatistiksel Özellikler (Varsayımlar)
    features['Lag_24'] = lag24
    features['Lag_48'] = lag24 # Varsayım: Dün ile önceki gün benzerdi
    features['Lag_168'] = lag168
    features['Lag_Mean_3Days'] = (lag24 * 2 + lag24) / 3 # Basitleştirilmiş ortalama
    
    features['Diff_24_48'] = 0 # Lag_48 = Lag_24 olduğu için fark 0
    features['Diff_Week'] = lag24 - lag168
    features['Ratio_to_Weekly_Mean'] = lag24 / (rolling168 + 0.001)
    
    features['Rolling_Mean_24'] = (lag24 + rolling168) / 2 # Yaklaşık değer
    features['Rolling_Std_24'] = 0.05 # Sabit varsayım 
    features['Rolling_Mean_168'] = rolling168
    features['EWMA_24'] = (lag24 * 0.7) + (rolling168 * 0.3) # Yakın geçmişe ağırlık
    
    # DataFrame oluştur
    df = pd.DataFrame([features])
    
    # Sütun sırasını eğitimdekiyle birebir aynı yapıyoruz.
    expected_order = [
        'Hour_Sin', 'Hour_Cos', 'Month_Sin', 'Month_Cos', 
        'Is_Weekend', 'Is_Peak_Hour', 'Is_Daytime', 'Solar_Potential',
        'Lag_24', 'Lag_48', 'Lag_168', 'Lag_Mean_3Days',
        'Diff_24_48', 'Diff_Week', 'Ratio_to_Weekly_Mean',
        'Rolling_Mean_24', 'Rolling_Std_24',
        'Rolling_Mean_168', 'EWMA_24'
    ]
    
    # Eksik sütun varsa hata vermesin, sırayı garantiye alsın
    return df[expected_order]