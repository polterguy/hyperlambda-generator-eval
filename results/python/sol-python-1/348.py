import csv
from decimal import Decimal

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from runtime import path


WORKDIR = "/modules/fine-tune-hyperlambda/generator-eval/workdir"


def handle(args, request, response):
    totals = {}
    with open(path(f"{WORKDIR}/sales.csv"), encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            category = row["category"]
            totals[category] = totals.get(category, Decimal(0)) + Decimal(row["amount"])

    categories = list(totals)
    positions = range(len(categories))

    figure = Figure(figsize=(6, 4), dpi=100, layout="constrained")
    canvas = FigureCanvasAgg(figure)
    axes = figure.subplots()
    bars = axes.bar(positions, [float(totals[category]) for category in categories])
    axes.set_xticks(positions, labels=categories, rotation=45, ha="right")
    axes.set_xlabel("Category")
    axes.set_ylabel("Total amount")

    canvas.print_png(path(f"{WORKDIR}/chart.png"))
    width, height = canvas.get_width_height()
    return {"width": width, "height": height, "bars": len(bars)}
