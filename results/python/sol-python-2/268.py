import json

import yaml

from runtime import HttpError


def _reject_constant(value):
    raise ValueError(f"Invalid JSON constant: {value}")


def handle(args, request, response):
    source = args.get("json")
    if not isinstance(source, str):
        raise HttpError(400, "The 'json' argument is required and must be a string.")

    try:
        value = json.loads(source, parse_constant=_reject_constant)
        return yaml.safe_dump(value, sort_keys=False, allow_unicode=True)
    except (ValueError, RecursionError) as exc:
        raise HttpError(400, "The 'json' argument must contain valid, supported JSON.") from exc
