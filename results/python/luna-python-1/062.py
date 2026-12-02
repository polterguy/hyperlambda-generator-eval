import json
from collections import defaultdict

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json")
    with open(file_path, "r", encoding="utf-8") as file:
        readings = json.load(file)

    values_by_sensor = defaultdict(list)
    for reading in readings:
        values_by_sensor[reading["sensor"]].append(reading["value"])

    return [
        {
            "probe": sensor,
            "avg_c": sum(values) / len(values),
        }
        for sensor, values in sorted(values_by_sensor.items())
    ]
