import json

from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json"), encoding="utf-8") as file:
        readings = json.load(file)

    totals = {}
    counts = {}
    for reading in readings:
        sensor = reading["sensor"]
        totals[sensor] = totals.get(sensor, 0) + reading["value"]
        counts[sensor] = counts.get(sensor, 0) + 1

    return [
        {"probe": sensor, "avg_c": totals[sensor] / counts[sensor]}
        for sensor in sorted(totals)
    ]
