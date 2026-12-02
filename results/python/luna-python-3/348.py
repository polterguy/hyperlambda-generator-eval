import csv
from collections import defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    csv_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"
    )
    chart_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/chart.png"
    )

    totals = defaultdict(float)
    try:
        with open(csv_path, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            if not {"amount", "category"}.issubset(reader.fieldnames or []):
                raise HttpError(400, "CSV must contain amount and category columns")
            for row in reader:
                totals[row["category"]] += float(row["amount"])
    except HttpError:
        raise
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise HttpError(400, f"Could not read sales CSV: {exc}")

    categories = list(totals)
    values = [totals[category] for category in categories]

    fig, ax = plt.subplots(figsize=(6, 4), dpi=100)
    bars = ax.bar(categories, values)
    ax.set_xlabel("Category")
    ax.set_ylabel("Amount")
    ax.bar_label(bars, fmt="%.2f", padding=3)
    fig.tight_layout()
    fig.savefig(chart_path, format="png", dpi=100)
    plt.close(fig)

    with Image.open(chart_path) as image:
        width, height = image.size

    return {"width": width, "height": height, "bars": len(bars)}
