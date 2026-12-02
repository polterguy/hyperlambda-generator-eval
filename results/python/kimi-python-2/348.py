import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    csv_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")
    out_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/chart.png")

    # Sum amount per category, preserving first-seen category order.
    sums = {}
    try:
        with open(csv_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                category = row["category"]
                amount = float(row["amount"])
                sums[category] = sums.get(category, 0.0) + amount
    except FileNotFoundError:
        raise HttpError(404, "sales.csv not found")
    except (KeyError, ValueError) as exc:
        raise HttpError(400, f"Invalid CSV content: {exc}")

    categories = list(sums.keys())
    values = [sums[c] for c in categories]

    # 6in x 4in at 100 dpi -> exactly 600 x 400 pixels.
    fig, ax = plt.subplots(figsize=(6, 4), dpi=100)
    ax.bar(categories, values, color="steelblue")
    ax.set_xlabel("Category")
    ax.set_ylabel("Sum of amount")
    ax.set_title("Sum of amount per category")
    fig.tight_layout()
    fig.savefig(out_path, dpi=100)
    plt.close(fig)

    with Image.open(out_path) as img:
        width, height = img.size

    log("info", "chart saved", chart=virtual(out_path), bars=len(categories))

    return {"width": width, "height": height, "bars": len(categories)}
