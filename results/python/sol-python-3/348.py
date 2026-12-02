import csv
from decimal import Decimal

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from PIL import Image

from runtime import path


WORKDIR = "/modules/fine-tune-hyperlambda/generator-eval/workdir"


def handle(args, request, response):
    totals = {}
    with open(path(f"{WORKDIR}/sales.csv"), encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            category = row["category"]
            totals[category] = totals.get(category, Decimal(0)) + Decimal(row["amount"])

    figure = Figure(figsize=(6, 4), dpi=100, layout="constrained")
    canvas = FigureCanvasAgg(figure)
    axes = figure.add_subplot()
    positions = range(len(totals))
    axes.bar(positions, [float(total) for total in totals.values()])
    axes.set_xticks(positions, labels=list(totals), rotation=45, ha="right")
    axes.set_xlabel("Category")
    axes.set_ylabel("Total amount")

    output = path(f"{WORKDIR}/chart.png")
    canvas.print_png(output)
    with Image.open(output) as image:
        width, height = image.size

    return {"width": width, "height": height, "bars": len(totals)}
