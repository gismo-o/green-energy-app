Geliştireceğimiz karmaşık modellerin başarısını ölçmek için bir referans noktası, yani bir **Baseline Modeli** oluşturduk.

- **Basit Feature Set ve Model:** En basit ve sezgisel mantığı kullandık: "Yarınki değer, bugünkü değere benzer." Bu hipotezi test etmek için modelimize tek bir özellik (`Lag_24` - 24 saat önceki oran) verdik ve basit bir **Lineer Regresyon** modeli eğittik.

- **Başarı Skoru:** Bu basit model, 2023 test verisi üzerinde **0.0515 MAE (Ortalama Mutlak Hata)** skoruna ulaştı. Bu, tahminlerimizin ortalama %5.15 saptığı anlamına gelir. Geliştireceğimiz XGBoost modellerinin amacı, bu skoru aşağı çekmektir.
