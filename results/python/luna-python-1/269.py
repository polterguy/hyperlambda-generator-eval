import json
from datetime import date, datetime

import yaml
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    config_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/config.yaml")
    with open(config_path, "r", encoding="utf-8") as f:
        content = yaml.safe_load(f)

    json_text = json.dumps(
        content,
        ensure_ascii=False,
        default=lambda value: value.isoformat()
        if isinstance(value, (date, datetime))
        else str(value),
    )
    return {"json": json_text}
