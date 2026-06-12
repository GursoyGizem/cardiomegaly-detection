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

## Proje Yapısı

```
cardiomegaly-detection/
├── data/
│   ├── raw/        # indirilen zip dosyası buraya
│   └── dataset/    # düzenlenmiş YOLO formatı (train/valid/test)
├── scripts/
│   ├── organize_dataset.py
│   ├── train.py
│   └── evaluate.py
├── runs/           # eğitim çıktıları
├── results/        # değerlendirme metrikleri ve grafikler
└── requirements.txt
```
