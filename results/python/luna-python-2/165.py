from runtime import HttpError, path, virtual, db_path, log
import yaml


def handle(args, request, response):
    config_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/config.yaml")
    with open(config_path, "r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict) or "currency" not in config:
        raise HttpError(500, "Configuration does not contain a currency key")

    return config["currency"]
