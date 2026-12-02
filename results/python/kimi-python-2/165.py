import yaml
from runtime import HttpError, path


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/config.yaml")
    try:
        with open(real_path, "r", encoding="utf-8") as f:
            config = yaml.safe_load(f)
    except FileNotFoundError:
        raise HttpError(404, "config.yaml not found")
    except yaml.YAMLError as e:
        raise HttpError(500, f"invalid YAML: {e}")

    if not isinstance(config, dict) or "currency" not in config:
        raise HttpError(500, 'config.yaml does not contain a "currency" key')

    return {"currency": config["currency"]}
