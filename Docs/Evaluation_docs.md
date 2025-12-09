Projemizin final çıktılarını ürettik ve modellerimizin başarısını hem regresyon hem de sınıflandırma metrikleriyle kapsamlı bir şekilde değerlendirdik.

- **Feature'ların Katkısı (Feature Importance):** Regresyon modelimizin Feature Importance grafiği, `Lag_24`'ün en önemli özellik olduğunu, ancak onu takiben `Rolling_Mean_168` (haftalık trend) gibi bizim türettiğimiz özelliklerin geldiğini gösterdi. Bu, Feature Engineering adımımızın modelin başarısına doğrudan ve anlamlı bir katkı yaptığını kanıtlamaktadır.
- **Model Seçimi:** Projemizde iki aşamalı bir yapı kullandık:
  1.  **XGBoost Regressor:** Sayısal tahmin (% Oran) için, çünkü zaman serisi verilerinde gradyan artırma modelleri yüksek performans gösterir.
  2.  **XGBoost Classifier:** Karar desteği (Fırsat/Standart) için, çünkü regresyon modelinin çıktılarını net iş kararlarına dönüştürme yeteneği yüksektir.

Bu iki model, birbirini tamamlayarak uçtan uca bir çözüm sunmaktadır.

**Final Metrikler:**

- **Accuracy:** ~%83
- **ROC-AUC:** ~%90
- **Precision (Yeşil Sınıfı):** ~%84 (Modelin "Fırsat" dediği durumların güvenilirliği).
- **Deployment:** Modeller, platform bağımsız çalışabilmesi için **JSON** formatında kaydedildi.
