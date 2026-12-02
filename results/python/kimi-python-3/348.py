import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

from runtime import HttpError, path, log


CSV_VIRTUAL = "/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"
CHART_VIRTUAL = "/modules/fine-tune-hyperlambda/generator-eval/workdir/chart.png"


def handle(args, request, response):
    csv_path = path(CSV_VIRTUAL)
    chart_path = path(CHART_VIRTUAL)

    # Sum amount per category, preserving order of first appearance.
    totals = {}
    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                category = row["category"]
                amount = float(row["amount"])
                totals[category] = totals.get(category, 0.0) + amount
    except FileNotFoundError:
        raise HttpError(400, "sales.csv not found")
    except (KeyError, ValueError) as exc:
        raise HttpError(400, f"Invalid CSV data: {exc}")

    categories = list(totals.keys())
    sums = totals.values()

    # 6in x 4in at 100 dpi -> 600 x 400 pixels.
    fig, ax = plt.subplots(figsize=(6, 4), dpi=100)
    bars = ax.bar(categories, sums, color="steelblue")
    ax.set_xlabel("Category")
    ax.set_ylabel("Sum of amount")
    ax.set_title("Sum of amount per category")
    ax.bar_label(bars, labels=[f"{v:g}" for v in sums])
    fig.tight_layout()
    fig.savefig(chart_path, dpi=100)
    plt.close(fig)

    with Image.open(chart_path) as img:
        width, height = img.size

    log("info", "Bar chart saved", bars=len(categories), width=width, height=height)

    return {"width": width, "height": height, "bars": len(categories)}
