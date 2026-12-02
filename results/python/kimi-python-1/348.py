import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    csv_real = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")

    totals = {}
    order = []
    try:
        with open(csv_real, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                category = (row.get("category") or "").strip()
                if not category:
                    continue
                raw = (row.get("amount") or "").strip()
                try:
                    amount = float(raw)
                except ValueError:
                    raise HttpError(400, "invalid amount value: %r" % raw)
                if category not in totals:
                    totals[category] = 0.0
                    order.append(category)
                totals[category] += amount
    except FileNotFoundError:
        raise HttpError(400, "sales.csv not found")

    categories = order
    sums = [totals[c] for c in categories]

    fig, ax = plt.subplots(figsize=(6, 4), dpi=100)
    ax.bar(categories, sums)
    ax.set_xlabel("category")
    ax.set_ylabel("amount")
    for i, value in enumerate(sums):
        ax.text(i, value, ("%g" % value), ha="center", va="bottom")
    fig.tight_layout()

    out_real = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/chart.png")
    fig.savefig(out_real, dpi=100)
    plt.close(fig)

    with Image.open(out_real) as img:
        width, height = img.size

    log("info", "chart rendered", bars=len(categories), width=width, height=height)

    return {"width": width, "height": height, "bars": len(categories)}
