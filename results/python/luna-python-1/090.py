import json

from runtime import HttpError, path


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json")

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            readings = json.load(file)
    except (OSError, json.JSONDecodeError):
        raise HttpError(400, "Unable to read readings.json")

    if not isinstance(readings, list) or not readings:
        raise HttpError(400, "readings.json must contain a non-empty array")

    values = []
    for reading in readings:
        if not isinstance(reading, dict):
            raise HttpError(400, "Each reading must be an object")
        value = reading.get("value")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise HttpError(400, "Each reading must have a numeric value")
        values.append(value)

    return {"average": sum(values) / len(values)}
