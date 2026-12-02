import json
import statistics

from runtime import HttpError, path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/readings.json"),
        encoding="utf-8",
    ) as file:
        readings = json.load(file)

    if not readings:
        raise HttpError(422, "Cannot calculate an average without readings.")

    return {"average": statistics.mean(reading["value"] for reading in readings)}
