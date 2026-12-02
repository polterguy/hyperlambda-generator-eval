import json

import yaml

from runtime import HttpError


def handle(args, request, response):
    if "json" not in args:
        raise HttpError(400, 'Missing mandatory argument "json".')

    raw = args["json"]
    if not isinstance(raw, str):
        raise HttpError(400, 'Argument "json" must be a string containing JSON.')

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HttpError(400, f'Argument "json" is not valid JSON: {exc}')

    yaml_text = yaml.safe_dump(
        data,
        allow_unicode=True,
        default_flow_style=False,
        sort_keys=False,
    )

    response.headers["Content-Type"] = "application/yaml; charset=utf-8"
    return yaml_text
