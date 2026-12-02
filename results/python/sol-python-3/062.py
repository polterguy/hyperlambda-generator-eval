import json
from collections import defaultdict
from statistics import mean

from runtime import path


def handle(args, request, response):
    filename = "/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json"
    with open(path(filename), encoding="utf-8") as file:
        readings = json.load(file)

    values_by_sensor = defaultdict(list)
    for reading in readings:
        values_by_sensor[reading["sensor"]].append(reading["value"])

    return [
        {"probe": sensor, "avg_c": mean(values_by_sensor[sensor])}
        for sensor in sorted(values_by_sensor)
    ]
