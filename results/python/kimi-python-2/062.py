import json

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json"), "r", encoding="utf-8") as f:
            readings = json.load(f)
    except FileNotFoundError:
        raise HttpError(404, "readings.json not found")
    except json.JSONDecodeError:
        raise HttpError(500, "readings.json is not valid JSON")

    totals = {}
    counts = {}
    for entry in readings:
        sensor = entry["sensor"]
        totals[sensor] = totals.get(sensor, 0.0) + float(entry["value"])
        counts[sensor] = counts.get(sensor, 0) + 1

    return [
        {"probe": sensor, "avg_c": totals[sensor] / counts[sensor]}
        for sensor in sorted(totals)
    ]
