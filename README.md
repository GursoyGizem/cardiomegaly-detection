# Kardiyomegali Tespiti (Chest X-Ray Object Detection)

Göğüs X-Ray görüntüleri üzerinde YOLOv8 ile kardiyomegali tespiti.
Veri seti: [cardiomegaly-vgutp (Roboflow Universe)](https://universe.roboflow.com/cardiomegaly-7aust/cardiomegaly-vgutp)

## Kurulum

```
pip install -r requirements.txt
```

## 1. Veri Setini İndirme (manuel)

1. [Roboflow Universe - cardiomegaly-vgutp](https://universe.roboflow.com/cardiomegaly-7aust/cardiomegaly-vgutp) sayfasına git.
2. **Download Dataset** butonuna tıkla.
3. Format olarak **YOLOv8** seç.
4. **download zip to computer** seçeneğini işaretleyip indir.
5. İndirilen `.zip` dosyasını bu projedeki `data/raw/` klasörüne koy (klasör adını değiştirmene gerek yok, script otomatik bulur).

## 2. Veri Setini Düzenleme

```
python scripts/organize_dataset.py
```

Bu script `data/raw/` içindeki zip dosyasını açar, `data/dataset/` altına
`train/`, `valid/`, `test/` (images + labels) ve `data.yaml` olacak şekilde
yerleştirir ve sınıf/görüntü sayıları özetini ekrana yazdırır.

## 3. Eğitim

```
python scripts/train.py
```

YOLOv8n (nano) ile `data/dataset/data.yaml` üzerinden eğitim başlatır.
Sonuçlar `runs/detect/` altına kaydedilir.

## 4. Değerlendirme ve Görselleştirme

```
python scripts/evaluate.py --weights runs/detect/train/weights/best.pt
```

Test seti üzerinde mAP@0.5, mAP@0.5:0.95, precision, recall ve IoU
dağılımını hesaplar; PR eğrisi, confusion matrix ve örnek tahmin
görsellerini `results/` klasörüne kaydeder.

## Sonuçlar

YOLOv8n modeli, CTR (kardiyotorasik oran) tabanlı stratified 5-fold çapraz
doğrulama ile 30 epoch eğitilmiştir. 5 kat üzerindeki ortalama ± standart
sapma değerleri:

| Metrik        | Ortalama | Std. Sapma |
|---------------|----------|------------|
| mAP@0.5       | 0.9879   | 0.0018     |
| mAP@0.5:0.95  | 0.7680   | 0.0107     |
| Precision     | 0.9768   | 0.0050     |
| Recall        | 0.9685   | 0.0077     |

Yani model, doğrulama setlerinde **~%98.8 mAP@0.5** ve **~%97-98 precision/recall**
ile kalp ve toraks sınırlarını yüksek doğrulukla tespit etmektedir.

![Fold bazında metrik karşılaştırması](assets/kfold_metrics_comparison.png)
![5 kat ortalama/std özet tablosu](assets/kfold_summary_table.png)

En iyi kat (fold_2) için karışıklık matrisi ve IoU dağılımı:

![Normalize edilmiş karışıklık matrisi](assets/confusion_matrix_normalized.png)
![IoU dağılımı (ortalama=0.870)](assets/iou_distribution.png)

Örnek tahmin görselleri (leftheart, rightheart, thorax kutuları):

<p>
  <img src="assets/sample_prediction_1.jpg" width="180" />
  <img src="assets/sample_prediction_2.jpg" width="180" />
  <img src="assets/sample_prediction_3.jpg" width="180" />
</p>

Detaylı analiz ve tartışma için bkz. [kardiyomegali_final_rapor.docx](kardiyomegali_final_rapor.docx).

## Proje Yapısı

```
cardiomegaly-detection/
├── data/
│   ├── raw/        # indirilen zip dosyası buraya
│   └── dataset/    # düzenlenmiş YOLO formatı (train/valid/test)
├── scripts/
│   ├── organize_dataset.py
│   ├── kfold_split.py
│   ├── train.py
│   ├── train_kfold.py
│   └── evaluate.py
├── assets/         # README için örnek sonuç görselleri
├── runs/           # eğitim çıktıları
├── results/        # değerlendirme metrikleri ve grafikler
└── requirements.txt
```
