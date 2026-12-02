import json
from datetime import date, datetime

import yaml
from runtime import path


def _encode_yaml_value(value):
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    raise TypeError(f"Cannot convert {type(value).__name__} to JSON")


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/config.yaml"),
        encoding="utf-8",
    ) as config_file:
        config = yaml.safe_load(config_file)

    return {
        "json": json.dumps(
            config, ensure_ascii=False, allow_nan=False, default=_encode_yaml_value
        )
    }
