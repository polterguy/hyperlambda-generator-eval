import json

import yaml

from runtime import HttpError


def handle(args, request, response):
    raw = args.get("json")
    if raw is None:
        raise HttpError(400, 'Missing mandatory argument "json".')
    if not isinstance(raw, str):
        raise HttpError(400, 'Argument "json" must be a string containing JSON.')

    try:
        data = json.loads(raw)
    except (json.JSONDecodeError, ValueError) as exc:
        raise HttpError(400, f'Argument "json" is not valid JSON: {exc}')

    return yaml.safe_dump(data, allow_unicode=True, default_flow_style=False, sort_keys=False)
