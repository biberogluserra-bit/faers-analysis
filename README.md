# Semaglutid ve FAERS bildirimleri

Bu çalışmada, FAERS’e kaydedilmiş semaglutid bildirimlerinde ciddiyet etiketini tahmin eden modelleri karşılaştırdım. Sonuçlar bildirimlerle sınırlıdır. İlacı kullanan kişilerde yan etki görülme olasılığını veya nedenselliği göstermez.

## Sonuçlar

[Model metrikleri](model-karsilastirma/sonuclar/metrikler.csv) · [Çapraz doğrulama](model-karsilastirma/sonuclar/nested_cv.csv) · [Tüm toplu çıktılar](model-karsilastirma/sonuclar/)

## Kod ve veri

- [Analiz defteri](analysis.ipynb) ve [keşifsel analiz](exploration.py) veri inceleme adımlarını içerir.
- [Model karşılaştırması](model-karsilastirma/README.md) bağımlılıkları ve deneyin nasıl tekrarlanacağını açıklar.
- Deneyi yeniden çalıştırmak için hazırlanmış veri dosyası gerekir. Vaka düzeyindeki veriler depoya dahil edilmemiştir.
