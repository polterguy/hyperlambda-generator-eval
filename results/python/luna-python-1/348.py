import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

from runtime import HttpError, path


def handle(args, request, response):
    source = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv"
    )
    target = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/chart.png"
    )

    totals = {}
    try:
        with open(source, "r", newline="", encoding="utf-8-sig") as csv_file:
            reader = csv.DictReader(csv_file)
            if not reader.fieldnames or not {"amount", "category"}.issubset(
                reader.fieldnames
            ):
                raise HttpError(400, "CSV must contain amount and category columns.")

            for row in reader:
                category = row.get("category")
                try:
                    amount = float(row["amount"])
                except (TypeError, ValueError, KeyError):
                    raise HttpError(400, "CSV contains an invalid amount.") from None
                totals[category] = totals.get(category, 0.0) + amount
    except FileNotFoundError:
        raise HttpError(404, "CSV file not found.") from None

    categories = list(totals)
    values = [totals[category] for category in categories]

    fig, ax = plt.subplots(figsize=(6, 4), dpi=100)
    bars = ax.bar(range(len(categories)), values)
    ax.set_xticks(range(len(categories)))
    ax.set_xticklabels(categories)
    ax.set_ylabel("Amount")
    ax.bar_label(bars, labels=[f"{value:g}" for value in values], padding=3)
    fig.tight_layout()

    os.makedirs(os.path.dirname(target), exist_ok=True)
    fig.savefig(target, format="png", dpi=100)
    plt.close(fig)

    with Image.open(target) as image:
        width, height = image.size

    return {"width": width, "height": height, "bars": len(categories)}
