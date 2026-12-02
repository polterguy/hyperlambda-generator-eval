import json
from statistics import mean

from runtime import path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json"),
        encoding="utf-8",
    ) as file:
        readings = json.load(file)

    return {"average": mean(entry["value"] for entry in readings) if readings else None}
