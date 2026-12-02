import json

import yaml

from runtime import HttpError, path, virtual, db_path, log


CONFIG_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/config.yaml"


def handle(args, request, response):
    real_path = path(CONFIG_PATH)

    try:
        with open(real_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except FileNotFoundError:
        raise HttpError(404, f"File not found: {CONFIG_PATH}")
    except yaml.YAMLError as e:
        raise HttpError(400, f"Invalid YAML in {CONFIG_PATH}: {e}")

    json_text = json.dumps(data, indent=2, default=str)

    return {"json": json_text}
