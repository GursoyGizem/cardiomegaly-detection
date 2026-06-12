import shutil
import sys
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
DATASET_DIR = ROOT / "data" / "dataset"
SPLITS = ["train", "valid", "test"]


def find_zip() -> Path:
    zips = sorted(RAW_DIR.glob("*.zip"))
    if not zips:
        sys.exit(f"data/raw/ içinde .zip dosyası bulunamadı. Lütfen önce dataseti indirip {RAW_DIR} klasörüne koyun.")
    if len(zips) > 1:
        print(f"Birden fazla zip bulundu, ilki kullanılacak: {zips[0].name}")
    return zips[0]


def extract(zip_path: Path) -> None:
    if DATASET_DIR.exists():
        shutil.rmtree(DATASET_DIR)
    DATASET_DIR.mkdir(parents=True)

    with zipfile.ZipFile(zip_path) as zf:
        zf.extractall(DATASET_DIR)

    entries = list(DATASET_DIR.iterdir())
    if len(entries) == 1 and entries[0].is_dir():
        wrapper = entries[0]
        for item in wrapper.iterdir():
            shutil.move(str(item), str(DATASET_DIR / item.name))
        wrapper.rmdir()


def fix_data_yaml() -> dict:
    yaml_path = DATASET_DIR / "data.yaml"
    if not yaml_path.exists():
        sys.exit("data.yaml bulunamadı, indirilen zip'in YOLOv8 formatında olduğundan emin olun.")

    with open(yaml_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    for split, folder in zip(SPLITS, ["train", "valid", "test"]):
        images_dir = DATASET_DIR / folder / "images"
        if images_dir.exists():
            data[split] = str(images_dir.resolve())

    data["path"] = str(DATASET_DIR.resolve())

    with open(yaml_path, "w", encoding="utf-8") as f:
        yaml.safe_dump(data, f, allow_unicode=True, sort_keys=False)

    return data


def summarize(data: dict) -> None:
    print(f"Sınıflar ({data.get('nc', '?')}): {data.get('names')}")
    for split, folder in zip(SPLITS, ["train", "valid", "test"]):
        images_dir = DATASET_DIR / folder / "images"
        labels_dir = DATASET_DIR / folder / "labels"
        if not images_dir.exists():
            print(f"{split:>6}: bulunamadı")
            continue
        n_images = len(list(images_dir.glob("*.*")))
        n_labels = len(list(labels_dir.glob("*.txt"))) if labels_dir.exists() else 0
        print(f"{split:>6}: {n_images} görüntü, {n_labels} etiket dosyası")


def main() -> None:
    zip_path = find_zip()
    print(f"Açılıyor: {zip_path.name}")
    extract(zip_path)
    data = fix_data_yaml()
    summarize(data)
    print(f"\nVeri seti hazır: {DATASET_DIR}")


if __name__ == "__main__":
    main()
