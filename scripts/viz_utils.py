import matplotlib.pyplot as plt
import pandas as pd


def save_metrics_table(metrics: dict, out_path, title: str = "Metrikler") -> None:
    fig, ax = plt.subplots(figsize=(5, 0.6 + 0.4 * len(metrics)))
    ax.axis("off")
    rows = [[name, f"{value:.4f}"] for name, value in metrics.items()]
    table = ax.table(cellText=rows, colLabels=["Metrik", "Değer"], loc="center", cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 1.5)
    ax.set_title(title, fontweight="bold", pad=20)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()


def save_fold_comparison(df: pd.DataFrame, out_path) -> None:
    metric_cols = [c for c in df.columns if c != "fold"]
    x = range(len(df))
    width = 0.8 / len(metric_cols)

    fig, ax = plt.subplots(figsize=(8, 5))
    for i, col in enumerate(metric_cols):
        offsets = [xi + (i - (len(metric_cols) - 1) / 2) * width for xi in x]
        ax.bar(offsets, df[col], width=width, label=col)

    ax.set_xticks(list(x))
    ax.set_xticklabels(df["fold"])
    ax.set_ylim(0, 1)
    ax.set_ylabel("Değer")
    ax.set_title("Fold Bazında Metrik Karşılaştırması")
    ax.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()


def save_summary_table(summary: pd.DataFrame, out_path) -> None:
    fig, ax = plt.subplots(figsize=(6, 1.5))
    ax.axis("off")
    rows = [[stat] + [f"{v:.4f}" for v in summary.loc[stat]] for stat in summary.index]
    table = ax.table(cellText=rows, colLabels=[""] + list(summary.columns), loc="center", cellLoc="center")
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 1.8)
    ax.set_title("Fold Ortalama ± Std", fontweight="bold", pad=20)
    plt.tight_layout()
    plt.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close()
