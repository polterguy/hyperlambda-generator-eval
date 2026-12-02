import json

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json")
    with open(real_path, "r", encoding="utf-8") as f:
        readings = json.load(f)

    values = [entry["value"] for entry in readings]
    average = sum(values) / len(values) if values else None

    return {"average": average}
