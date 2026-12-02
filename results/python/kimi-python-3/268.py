import json

import yaml

from runtime import HttpError


def handle(args, request, response):
    if "json" not in args or args["json"] is None:
        raise HttpError(400, "missing mandatory argument: json")

    raw = args["json"]
    if not isinstance(raw, str):
        raise HttpError(400, 'argument "json" must be a string')

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HttpError(400, f'argument "json" is not valid JSON: {exc.msg}')

    try:
        yaml_text = yaml.safe_dump(
            data,
            allow_unicode=True,
            default_flow_style=False,
            sort_keys=False,
        )
    except yaml.YAMLError as exc:
        raise HttpError(400, f"could not convert value to YAML: {exc}")

    response.headers["Content-Type"] = "text/yaml; charset=utf-8"
    return yaml_text
