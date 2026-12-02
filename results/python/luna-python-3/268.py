import json as jsonlib

import yaml
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    value = args.get("json")
    if not isinstance(value, str):
        raise HttpError(400, '"json" must be a string')

    try:
        parsed = jsonlib.loads(value)
    except jsonlib.JSONDecodeError:
        raise HttpError(400, '"json" must contain valid JSON')

    return yaml.safe_dump(parsed, sort_keys=False, allow_unicode=True)
