# Semaglutid ve FAERS bildirimleri

Bu çalışmada, FAERS’e kaydedilmiş semaglutid bildirimlerinde ciddiyet etiketini tahmin eden modelleri karşılaştırdım. Sonuçlar bildirimlerle sınırlıdır. İlacı kullanan kişilerde yan etki görülme olasılığını veya nedenselliği göstermez.

## Güncel deney · 5 × 3 iç içe çapraz doğrulama

[Kurulum ve çalıştırma](egitim-ve-kontrol/README.md) · [Eğitim kodu](egitim-ve-kontrol/KUBFD/2026-12-18_v13_Nihai_5x3/2026-12-18_v13_Nihai_5x3_Deney.py) · [Deney ayarları](egitim-ve-kontrol/KUBFD/2026-12-18_v13_Nihai_5x3/2026-12-18_v13_Nihai_5x3_Plan.json) · [Kontrol kodu](egitim-ve-kontrol/KUBFD/2026-12-19_v20_Calisma_Arsivi/2026-12-19_v20_Calisma_Arsivi_Kontrol.py)

Beş model, kaynak ülke bilgisi dahil edilerek ve çıkarılarak aynı veri bölmelerinde karşılaştırılır. Ülke bazında gruplandırılmış doğrulama ayrı ele alınır. Güncel sürümün çalıştırılması özel araştırma dosyalarını gerektirir.

## Önceki analizin sonuçları

[Model metrikleri](model-karsilastirma/sonuclar/metrikler.csv) · [Çapraz doğrulama](model-karsilastirma/sonuclar/nested_cv.csv) · [Tüm toplu çıktılar](model-karsilastirma/sonuclar/)

## Önceki analizin kodu ve veri incelemesi

- [Analiz defteri](analysis.ipynb) ve [keşifsel analiz](exploration.py) veri inceleme adımlarını içerir.
- [Model karşılaştırması](model-karsilastirma/README.md) bağımlılıkları ve deneyin nasıl tekrarlanacağını açıklar.
- Deneyi yeniden çalıştırmak için hazırlanmış veri dosyası gerekir. Vaka düzeyindeki veriler depoya dahil edilmemiştir.
