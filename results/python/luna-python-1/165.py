import yaml
from runtime import HttpError, path


def handle(args, request, response):
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/config.yaml"), encoding="utf-8") as f:
            config = yaml.safe_load(f)
    except OSError:
        raise HttpError(500, "Unable to read configuration file")

    if not isinstance(config, dict) or "currency" not in config:
        raise HttpError(500, "Configuration does not contain a currency value")

    return config["currency"]
