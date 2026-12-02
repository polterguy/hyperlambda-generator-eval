import json

from runtime import HttpError, path


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json")

    try:
        with open(real_path, "r", encoding="utf-8") as fh:
            readings = json.load(fh)
    except FileNotFoundError:
        raise HttpError(404, "readings.json not found")
    except json.JSONDecodeError as exc:
        raise HttpError(500, f"could not parse readings.json: {exc}")

    if not isinstance(readings, list):
        raise HttpError(500, "readings.json does not contain a JSON array")

    totals = {}
    counts = {}
    for entry in readings:
        if not isinstance(entry, dict) or "sensor" not in entry or "value" not in entry:
            continue
        sensor = str(entry["sensor"])
        try:
            value = float(entry["value"])
        except (TypeError, ValueError):
            continue
        totals[sensor] = totals.get(sensor, 0.0) + value
        counts[sensor] = counts.get(sensor, 0) + 1

    return [
        {"probe": sensor, "avg_c": totals[sensor] / counts[sensor]}
        for sensor in sorted(totals)
    ]
