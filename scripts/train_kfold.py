import argparse
from pathlib import Path

import gc

import pandas as pd
import torch
from ultralytics import YOLO

from viz_utils import save_fold_comparison, save_summary_table

ROOT = Path(__file__).resolve().parent.parent
FOLDS_DIR = ROOT / "data" / "dataset" / "folds"
RESULTS_DIR = ROOT / "results"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="yolov8n.pt")
    parser.add_argument("--epochs", type=int, default=10)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--batch", type=int, default=16)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    fold_dirs = sorted(FOLDS_DIR.glob("fold_*"))
    if not fold_dirs:
        raise SystemExit(f"{FOLDS_DIR} bulunamadı. Önce scripts/kfold_split.py çalıştırın.")

    RESULTS_DIR.mkdir(exist_ok=True)
    rows = []

    for fold_dir in fold_dirs:
        data_yaml = fold_dir / "data.yaml"
        fold_name = fold_dir.name
        run_dir = ROOT / "runs" / "detect" / f"kfold_{fold_name}"
        best_weights = run_dir / "weights" / "best.pt"

        already_done = False
        if best_weights.exists():
            results_csv = run_dir / "results.csv"
            if results_csv.exists():
                n_epochs = sum(1 for _ in results_csv.open()) - 1
                already_done = n_epochs >= args.epochs

        if already_done:
            model = YOLO(str(best_weights))
        else:
            print(f"\n=== {fold_name} ===")
            model = YOLO(args.model)
            model.train(
                data=str(data_yaml),
                epochs=args.epochs,
                imgsz=args.imgsz,
                batch=args.batch,
                workers=args.workers,
                name=f"kfold_{fold_name}",
                project=str(ROOT / "runs" / "detect"),
                exist_ok=True,
            )

        metrics = model.val(data=str(data_yaml), project=str(RESULTS_DIR / "kfold"), name=fold_name, exist_ok=True)

        rows.append({
            "fold": fold_name,
            "mAP50": metrics.box.map50,
            "mAP50-95": metrics.box.map,
            "precision": metrics.box.mp,
            "recall": metrics.box.mr,
        })

        del model, metrics
        gc.collect()
        torch.cuda.empty_cache()

    df = pd.DataFrame(rows)
    summary = df.drop(columns="fold").agg(["mean", "std"])
    df.to_csv(RESULTS_DIR / "kfold_results.csv", index=False)
    summary.to_csv(RESULTS_DIR / "kfold_summary.csv")
    save_fold_comparison(df, RESULTS_DIR / "kfold_metrics_comparison.png")
    save_summary_table(summary, RESULTS_DIR / "kfold_summary_table.png")

    print(df.to_string(index=False))
    print(summary.to_string())
    print(f"\nKaydedildi: {RESULTS_DIR / 'kfold_results.csv'}, {RESULTS_DIR / 'kfold_summary.csv'}, "
          f"{RESULTS_DIR / 'kfold_metrics_comparison.png'}, {RESULTS_DIR / 'kfold_summary_table.png'}")
    print(f"Her fold için confusion matrix / PR eğrisi: {RESULTS_DIR / 'kfold'}/<fold_adı>/")


if __name__ == "__main__":
    main()
