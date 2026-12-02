import json

import yaml

from runtime import HttpError, path


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/config.yaml")
    try:
        with open(real_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except FileNotFoundError:
        raise HttpError(404, "config.yaml not found")
    except yaml.YAMLError as e:
        raise HttpError(422, f"invalid YAML: {e}")
    return {"json": json.dumps(data, indent=2)}
