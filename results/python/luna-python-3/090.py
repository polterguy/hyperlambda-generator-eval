import json

from runtime import HttpError, path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json")

    with open(file_path, "r", encoding="utf-8") as file:
        readings = json.load(file)

    if not isinstance(readings, list):
        raise HttpError(422, "Readings must be an array")
    if not readings:
        raise HttpError(422, "Cannot calculate the average of an empty array")

    values = []
    for reading in readings:
        value = reading.get("value") if isinstance(reading, dict) else None
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise HttpError(422, "Each reading must have a numeric value")
        values.append(value)

    return {"average": sum(values) / len(values)}
