import json

from runtime import HttpError, path


def handle(args, request, response):
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json"), encoding="utf-8") as file:
            readings = json.load(file)
    except (OSError, json.JSONDecodeError) as exc:
        raise HttpError(500, "Could not read readings") from exc

    if not isinstance(readings, list):
        raise HttpError(422, "Readings must be an array")
    if not readings:
        raise HttpError(422, "Cannot calculate an average for an empty array")

    values = []
    for reading in readings:
        if not isinstance(reading, dict) or not isinstance(reading.get("value"), (int, float)) or isinstance(reading["value"], bool):
            raise HttpError(422, "Each reading must have a numeric value")
        values.append(reading["value"])

    return {"average": sum(values) / len(values)}
