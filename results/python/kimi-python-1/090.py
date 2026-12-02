import json

from runtime import HttpError, path


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json")

    try:
        with open(real_path, "r", encoding="utf-8") as f:
            readings = json.load(f)
    except FileNotFoundError:
        raise HttpError(404, "readings file not found")
    except json.JSONDecodeError:
        raise HttpError(400, "readings file is not valid JSON")

    if not isinstance(readings, list):
        raise HttpError(400, "readings file must contain a JSON array")

    values = []
    for entry in readings:
        if not isinstance(entry, dict) or "value" not in entry:
            raise HttpError(400, "each reading must have a 'value' property")
        values.append(entry["value"])

    if not values:
        raise HttpError(400, "no readings found")

    return {"average": sum(values) / len(values)}
