import csv
from decimal import Decimal

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from PIL import Image
from runtime import path


def handle(args, request, response):
    workdir = "/modules/fine-tune-hyperlambda/generator-eval/workdir"
    totals = {}
    with open(path(f"{workdir}/sales.csv"), encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            category = row["category"]
            totals[category] = totals.get(category, Decimal(0)) + Decimal(row["amount"])

    figure = Figure(figsize=(6, 4), dpi=100, layout="constrained")
    canvas = FigureCanvasAgg(figure)
    axes = figure.subplots()
    positions = list(range(len(totals)))
    axes.bar(positions, [float(total) for total in totals.values()])
    axes.set_xticks(positions, labels=list(totals), rotation=45, ha="right")
    axes.set_xlabel("Category")
    axes.set_ylabel("Total amount")

    destination = path(f"{workdir}/chart.png")
    canvas.print_png(destination)
    with Image.open(destination) as image:
        width, height = image.size

    return {"width": width, "height": height, "bars": len(totals)}
