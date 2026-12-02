import json

import yaml
from runtime import HttpError


def handle(args, request, response):
    value = args.get("json")
    if not isinstance(value, str):
        raise HttpError(400, 'The "json" argument is required and must be a string.')

    try:
        data = json.loads(value)
    except json.JSONDecodeError as exc:
        raise HttpError(400, f"Invalid JSON: {exc.msg}.") from exc

    return yaml.safe_dump(data, sort_keys=False, allow_unicode=True)
