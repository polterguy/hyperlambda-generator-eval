import yaml
from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/config.yaml"), encoding="utf-8") as file:
        config = yaml.safe_load(file)
    return {"currency": config["currency"]}
