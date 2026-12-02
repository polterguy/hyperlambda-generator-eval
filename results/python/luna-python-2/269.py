import json
import yaml
from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/config.yaml"), "r", encoding="utf-8") as f:
        content = yaml.safe_load(f)
    return {"json": json.dumps(content)}
