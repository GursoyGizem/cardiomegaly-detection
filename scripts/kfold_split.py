import shutil
from pathlib import Path

import yaml
from sklearn.model_selection import StratifiedKFold

ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT / "data" / "dataset"
ALL_DIR = DATASET_DIR / "all"
FOLDS_DIR = DATASET_DIR / "folds"
N_FOLDS = 5
SEED = 42
CTR_THRESHOLD = 0.5

CLASS_NAMES = ["leftheart", "rightheart", "thorax"]
LEFT, RIGHT, THORAX = 0, 1, 2


def pool_all_images() -> None:
    images_dir = ALL_DIR / "images"
    labels_dir = ALL_DIR / "labels"
    images_dir.mkdir(parents=True, exist_ok=True)
    labels_dir.mkdir(parents=True, exist_ok=True)

    for split in ("train", "valid", "test"):
        split_images_dir = DATASET_DIR / split / "images"
        split_labels_dir = DATASET_DIR / split / "labels"
        if not split_images_dir.exists():
            continue
        for img_path in list(split_images_dir.iterdir()):
            shutil.move(str(img_path), str(images_dir / img_path.name))
        if split_labels_dir.exists():
            for label_path in list(split_labels_dir.iterdir()):
                shutil.move(str(label_path), str(labels_dir / label_path.name))
        shutil.rmtree(DATASET_DIR / split)


def compute_ctr_label(label_path: Path) -> int:
    widths = {}
    for line in label_path.read_text().strip().splitlines():
        if not line.strip():
            continue
        parts = line.split()
        cls = int(parts[0])
        w = float(parts[3])
        widths[cls] = w

    if THORAX not in widths or widths[THORAX] == 0:
        return 0

    ctr = (widths.get(LEFT, 0) + widths.get(RIGHT, 0)) / widths[THORAX]
    return int(ctr >= CTR_THRESHOLD)


def main() -> None:
    if not (DATASET_DIR / "all" / "images").exists():
        pool_all_images()

    images_dir = ALL_DIR / "images"
    labels_dir = ALL_DIR / "labels"

    images = sorted(p for p in images_dir.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})
    labels = [compute_ctr_label(labels_dir / f"{img.stem}.txt") for img in images]

    n_cardiomegaly = sum(labels)
    print(f"Toplam görüntü: {len(images)}")
    print(f"CTR>={CTR_THRESHOLD}: {n_cardiomegaly}")
    print(f"CTR<{CTR_THRESHOLD}: {len(images) - n_cardiomegaly}")

    skf = StratifiedKFold(n_splits=N_FOLDS, shuffle=True, random_state=SEED)

    if FOLDS_DIR.exists():
        shutil.rmtree(FOLDS_DIR)
    FOLDS_DIR.mkdir(parents=True)

    for fold_idx, (train_idx, val_idx) in enumerate(skf.split(images, labels)):
        fold_dir = FOLDS_DIR / f"fold_{fold_idx}"
        fold_dir.mkdir()

        train_paths = [str((images_dir / images[i].name).resolve()) for i in train_idx]
        val_paths = [str((images_dir / images[i].name).resolve()) for i in val_idx]

        (fold_dir / "train.txt").write_text("\n".join(train_paths), encoding="utf-8")
        (fold_dir / "val.txt").write_text("\n".join(val_paths), encoding="utf-8")

        data_yaml = {
            "path": str(ALL_DIR.resolve()),
            "train": str((fold_dir / "train.txt").resolve()),
            "val": str((fold_dir / "val.txt").resolve()),
            "nc": len(CLASS_NAMES),
            "names": CLASS_NAMES,
        }
        (fold_dir / "data.yaml").write_text(yaml.safe_dump(data_yaml, allow_unicode=True, sort_keys=False), encoding="utf-8")

        train_pos = sum(labels[i] for i in train_idx)
        val_pos = sum(labels[i] for i in val_idx)
        print(f"fold_{fold_idx}: train={len(train_idx)} (cardiomegaly={train_pos}), "
              f"val={len(val_idx)} (cardiomegaly={val_pos})")

    print(f"\n{N_FOLDS} fold oluşturuldu: {FOLDS_DIR}")


if __name__ == "__main__":
    main()
