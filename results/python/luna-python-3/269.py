import json
import yaml

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    config_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/config.yaml")
    try:
        with open(config_path, "r", encoding="utf-8") as file:
            content = yaml.safe_load(file)
        json_text = json.dumps(
            content,
            ensure_ascii=False,
            default=lambda value: value.isoformat() if hasattr(value, "isoformat") else str(value),
        )
    except Exception as exc:
        raise HttpError(500, f"Unable to load configuration: {exc}")

    return {"json": json_text}
