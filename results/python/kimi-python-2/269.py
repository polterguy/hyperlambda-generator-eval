import json

import yaml

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/config.yaml")

    try:
        with open(real_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except FileNotFoundError:
        raise HttpError(404, "Config file not found")
    except yaml.YAMLError as e:
        raise HttpError(400, f"Invalid YAML: {e}")

    json_text = json.dumps(data, indent=2, default=str)
    return {"json": json_text}
