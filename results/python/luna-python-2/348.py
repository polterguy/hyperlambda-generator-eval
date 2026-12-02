import csv

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    source = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/sales.csv")
    output = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/chart.png")

    totals = {}
    with open(source, newline="", encoding="utf-8-sig") as csv_file:
        reader = csv.DictReader(csv_file)
        if not reader.fieldnames or not {"amount", "category"}.issubset(reader.fieldnames):
            raise HttpError(400, "CSV must contain amount and category columns")

        for row in reader:
            category = row["category"]
            try:
                amount = float(row["amount"])
            except (TypeError, ValueError):
                raise HttpError(400, "CSV contains an invalid amount")
            totals[category] = totals.get(category, 0.0) + amount

    categories = list(totals)
    values = [totals[category] for category in categories]

    figure, axis = plt.subplots(figsize=(6, 4), dpi=100)
    axis.bar(categories, values)
    axis.set_xlabel("Category")
    axis.set_ylabel("Amount")
    axis.tick_params(axis="x", labelrotation=30)
    figure.tight_layout()
    figure.savefig(output, format="png", dpi=100)
    plt.close(figure)

    return {"width": 600, "height": 400, "bars": len(categories)}
