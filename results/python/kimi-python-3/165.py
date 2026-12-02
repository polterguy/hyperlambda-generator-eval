import yaml
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/config.yaml")
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        raise HttpError(404, "Configuration file not found")
    except yaml.YAMLError:
        raise HttpError(500, "Failed to parse configuration file")

    if not isinstance(config, dict) or "currency" not in config:
        raise HttpError(404, "Key 'currency' not found in configuration")

    return {"currency": config["currency"]}
