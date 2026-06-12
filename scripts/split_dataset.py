import random
import shutil
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATASET_DIR = ROOT / "data" / "dataset"
TRAIN_DIR = DATASET_DIR / "train"
SPLIT_RATIOS = {"train": 0.6, "valid": 0.2, "test": 0.2}
SEED = 42


def merge_back_into_train() -> None:
    images_dir = TRAIN_DIR / "images"
    labels_dir = TRAIN_DIR / "labels"

    for split in ("valid", "test"):
        split_images_dir = DATASET_DIR / split / "images"
        split_labels_dir = DATASET_DIR / split / "labels"
        if not split_images_dir.exists():
            continue
        for img_path in list(split_images_dir.iterdir()):
            shutil.move(str(img_path), str(images_dir / img_path.name))
        if split_labels_dir.exists():
            for label_path in list(split_labels_dir.iterdir()):
                shutil.move(str(label_path), str(labels_dir / label_path.name))


def main() -> None:
    images_dir = TRAIN_DIR / "images"
    labels_dir = TRAIN_DIR / "labels"

    merge_back_into_train()

    images = sorted(p for p in images_dir.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})
    random.Random(SEED).shuffle(images)

    n = len(images)
    n_train = int(n * SPLIT_RATIOS["train"])
    n_valid = int(n * SPLIT_RATIOS["valid"])

    splits = {
        "train": images[:n_train],
        "valid": images[n_train:n_train + n_valid],
        "test": images[n_train + n_valid:],
    }

    for split, files in splits.items():
        split_images_dir = DATASET_DIR / split / "images"
        split_labels_dir = DATASET_DIR / split / "labels"
        split_images_dir.mkdir(parents=True, exist_ok=True)
        split_labels_dir.mkdir(parents=True, exist_ok=True)

        for img_path in files:
            label_path = labels_dir / f"{img_path.stem}.txt"
            dest_img = split_images_dir / img_path.name
            if split != "train":
                shutil.move(str(img_path), str(dest_img))
                if label_path.exists():
                    shutil.move(str(label_path), str(split_labels_dir / label_path.name))

    for split, files in splits.items():
        print(f"{split:>6}: {len(files)} görüntü")

    yaml_path = DATASET_DIR / "data.yaml"
    data = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    for split, folder in [("train", "train"), ("val", "valid"), ("test", "test")]:
        data[split] = str((DATASET_DIR / folder / "images").resolve())
    yaml_path.write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    print("\ndata.yaml güncellendi.")


if __name__ == "__main__":
    main()
