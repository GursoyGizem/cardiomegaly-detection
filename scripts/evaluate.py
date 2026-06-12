import argparse
from pathlib import Path

import cv2
import matplotlib.pyplot as plt
import numpy as np
import yaml
from ultralytics import YOLO

from viz_utils import save_metrics_table

ROOT = Path(__file__).resolve().parent.parent
DATA_YAML = ROOT / "data" / "dataset" / "data.yaml"
FOLDS_DIR = ROOT / "data" / "dataset" / "folds"
RESULTS_DIR = ROOT / "results"


def default_data_yaml() -> Path:
    if DATA_YAML.exists():
        return DATA_YAML
    fold_yamls = sorted(FOLDS_DIR.glob("fold_*/data.yaml"))
    if fold_yamls:
        print(f"data/dataset/data.yaml bulunamadı, kullanılıyor: {fold_yamls[0]}")
        return fold_yamls[0]
    raise SystemExit("Hiçbir data.yaml bulunamadı. Önce organize_dataset.py veya kfold_split.py çalıştırın.")


def resolve_image_paths(value: str, dataset_root: Path) -> list[Path]:
    p = Path(value)
    if not p.is_absolute():
        p = dataset_root / value
    if p.is_file() and p.suffix == ".txt":
        return [Path(line.strip()) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]
    if p.is_dir():
        return sorted(q for q in p.glob("*.*") if q.suffix.lower() in {".jpg", ".jpeg", ".png"})
    return []


def label_path_for(img_path: Path) -> Path:
    parts = list(img_path.parts)
    for i, part in enumerate(parts):
        if part == "images":
            parts[i] = "labels"
            break
    return Path(*parts).with_suffix(".txt")


def yolo_to_xyxy(box, img_w, img_h):
    cx, cy, w, h = box
    x1 = (cx - w / 2) * img_w
    y1 = (cy - h / 2) * img_h
    x2 = (cx + w / 2) * img_w
    y2 = (cy + h / 2) * img_h
    return [x1, y1, x2, y2]


def iou(box1, box2):
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])
    inter = max(0, x2 - x1) * max(0, y2 - y1)
    area1 = (box1[2] - box1[0]) * (box1[3] - box1[1])
    area2 = (box2[2] - box2[0]) * (box2[3] - box2[1])
    union = area1 + area2 - inter
    return inter / union if union > 0 else 0.0


def load_gt_boxes(label_path: Path, img_w, img_h):
    boxes = []
    if not label_path.exists():
        return boxes
    for line in label_path.read_text().strip().splitlines():
        if not line.strip():
            continue
        cls, cx, cy, w, h = (float(x) for x in line.split())
        boxes.append((int(cls), yolo_to_xyxy((cx, cy, w, h), img_w, img_h)))
    return boxes


def compute_iou_distribution(model, image_paths: list[Path], conf=0.25):
    ious = []
    for img_path in image_paths:
        img = cv2.imread(str(img_path))
        if img is None:
            continue
        h, w = img.shape[:2]
        gt_boxes = load_gt_boxes(label_path_for(img_path), w, h)
        if not gt_boxes:
            continue

        result = model.predict(source=str(img_path), conf=conf, verbose=False)[0]
        pred_boxes = result.boxes.xyxy.cpu().numpy().tolist() if result.boxes is not None else []

        for _, gt_box in gt_boxes:
            best_iou = max((iou(gt_box, pb) for pb in pred_boxes), default=0.0)
            ious.append(best_iou)

    return np.array(ious)


def plot_iou_distribution(ious, out_path):
    plt.figure(figsize=(6, 4))
    plt.hist(ious, bins=20, range=(0, 1), color="steelblue", edgecolor="black")
    plt.xlabel("IoU")
    plt.ylabel("Görüntü/Kutu sayısı")
    plt.title(f"IoU Dağılımı (ortalama={ious.mean():.3f})" if len(ious) else "IoU Dağılımı (veri yok)")
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()


def save_sample_predictions(model, image_paths: list[Path], out_dir: Path, n=6, conf=0.25):
    out_dir.mkdir(parents=True, exist_ok=True)
    for img_path in image_paths[:n]:
        result = model.predict(source=str(img_path), conf=conf, verbose=False)[0]
        annotated = result.plot()
        cv2.imwrite(str(out_dir / img_path.name), annotated)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", required=True, help="Eğitilmiş model ağırlığı (.pt)")
    parser.add_argument("--data", default=None, help="data.yaml yolu:")
    parser.add_argument("--conf", type=float, default=0.25)
    args = parser.parse_args()

    data_yaml = Path(args.data) if args.data else default_data_yaml()
    RESULTS_DIR.mkdir(exist_ok=True)
    model = YOLO(args.weights)

    data_cfg = yaml.safe_load(data_yaml.read_text(encoding="utf-8"))
    split = "test" if "test" in data_cfg else "val"

    metrics = model.val(data=str(data_yaml), split=split, project=str(RESULTS_DIR), name="val")

    metric_values = {
        "mAP@0.5": metrics.box.map50,
        "mAP@0.5:0.95": metrics.box.map,
        "Precision": metrics.box.mp,
        "Recall": metrics.box.mr,
    }
  
    for name, value in metric_values.items():
        print(f"{name:<14}: {value:.4f}")
    save_metrics_table(metric_values, RESULTS_DIR / "metrics_table.png", title=f"Metrikler ({split} seti)")

    dataset_root = Path(data_cfg["path"])
    image_paths = resolve_image_paths(data_cfg[split], dataset_root)

    if image_paths:
        ious = compute_iou_distribution(model, image_paths, conf=args.conf)
        if len(ious):
            print(f"Ortalama IoU: {ious.mean():.4f}")
            print(f"Medyan IoU:   {np.median(ious):.4f}")
        plot_iou_distribution(ious, RESULTS_DIR / "iou_distribution.png")

        save_sample_predictions(model, image_paths, RESULTS_DIR / "sample_predictions")
        print(f"\nGörselleştirmeler kaydedildi: {RESULTS_DIR}")
    else:
        print(f"Değerlendirme görüntüleri bulunamadı: {data_cfg[split]}")


if __name__ == "__main__":
    main()
