from runtime import HttpError, path, virtual, db_path, log
import yaml


def handle(args, request, response):
    config_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/config.yaml")
    with open(config_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)

    if not isinstance(config, dict) or "currency" not in config:
        raise HttpError(500, "The configuration does not contain a currency value.")

    return config["currency"]
