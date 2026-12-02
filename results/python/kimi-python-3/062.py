import json

from runtime import HttpError, path

READINGS_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json"


def handle(args, request, response):
    try:
        with open(path(READINGS_PATH), "r", encoding="utf-8") as f:
            readings = json.load(f)
    except OSError as e:
        raise HttpError(400, f"Could not read readings file: {e}")
    except json.JSONDecodeError as e:
        raise HttpError(400, f"Readings file is not valid JSON: {e}")

    if not isinstance(readings, list):
        raise HttpError(400, "Readings file must contain a JSON array")

    totals = {}
    counts = {}
    for entry in readings:
        if not isinstance(entry, dict) or "sensor" not in entry or "value" not in entry:
            raise HttpError(400, "Each reading must have 'sensor' and 'value' properties")
        sensor = entry["sensor"]
        value = entry["value"]
        if not isinstance(value, (int, float)):
            raise HttpError(400, f"Reading for sensor '{sensor}' has a non-numeric value")
        totals[sensor] = totals.get(sensor, 0) + value
        counts[sensor] = counts.get(sensor, 0) + 1

    return [
        {"probe": sensor, "avg_c": totals[sensor] / counts[sensor]}
        for sensor in sorted(totals)
    ]
