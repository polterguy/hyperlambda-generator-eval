import json

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json")

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            readings = json.load(f)
    except FileNotFoundError:
        raise HttpError(404, "readings.json not found")
    except json.JSONDecodeError:
        raise HttpError(400, "readings.json is not valid JSON")

    if not isinstance(readings, list) or len(readings) == 0:
        raise HttpError(400, "readings.json contains no entries")

    values = [float(entry["value"]) for entry in readings]
    average = sum(values) / len(values)

    return {"average": average}
