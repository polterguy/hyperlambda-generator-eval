import json
from datetime import date, datetime

import yaml

from runtime import path


def _json_default(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    raise TypeError(f"Cannot serialize {type(value).__name__} as JSON")


def handle(args, request, response):
    filename = "/modules/fine-tune-hyperlambda/generator-eval/workdir/config.yaml"
    with open(path(filename), encoding="utf-8") as source:
        content = yaml.safe_load(source)
    return {"json": json.dumps(content, default=_json_default, allow_nan=False)}
