Projenin en kritik adımıdır. Ham veriyi, modelimizin öğrenebileceği "akıllı" ipuçlarına dönüştürdük. Temel amacımız, EDA'da keşfettiğimiz saatlik, mevsimsel ve haftalık döngüleri matematiksel olarak ifade etmektir.

- **Türetilen Değişkenler ve Etkileri:**
  - **Döngüsel Özellikler (`Sin/Cos`):** Saatin 23'ten 0'a geçmesi gibi döngüsel zaman kavramlarını modele doğru bir şekilde öğrettik.
  - **Gecikmeli Değişkenler (`Lag`):** Modele `Lag_24` (dün) ve `Lag_168` (geçen hafta) gibi özelliklerle bir "hafıza" kazandırdık.
  - **İstatistiksel Trendler (`Rolling`, `EWMA`):** Modelin sadece anlık değerlere değil, son 24 saat veya son 1 haftanın genel trendine de bakmasını sağladık.
  - **Sektör Bilgisi (`Is_Peak_Hour`):** Türkiye enerji piyasasının "Puant Saati" (17:00-22:00) bilgisini modele bir işaret olarak vererek, kritik saatlerde daha doğru tahminler yapmasını hedefledik.
