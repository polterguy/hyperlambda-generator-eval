import json
from collections import defaultdict

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json")
    with open(file_path, "r", encoding="utf-8") as f:
        readings = json.load(f)

    if not isinstance(readings, list):
        raise HttpError(500, "Readings file must contain an array")

    totals = defaultdict(float)
    counts = defaultdict(int)

    for reading in readings:
        if not isinstance(reading, dict):
            raise HttpError(500, "Invalid reading in file")
        sensor = reading.get("sensor")
        value = reading.get("value")
        if not isinstance(sensor, str) or isinstance(value, bool) or not isinstance(value, (int, float)):
            raise HttpError(500, "Invalid sensor or value in file")
        totals[sensor] += value
        counts[sensor] += 1

    return [
        {"probe": sensor, "avg_c": totals[sensor] / counts[sensor]}
        for sensor in sorted(totals)
    ]
