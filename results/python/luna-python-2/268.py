import json

import yaml
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "json" not in args or not isinstance(args["json"], str):
        raise HttpError(400, '"json" must be a string')

    try:
        value = json.loads(
            args["json"],
            parse_constant=lambda value: (_ for _ in ()).throw(
                ValueError(f"Invalid JSON constant: {value}")
            ),
        )
    except (json.JSONDecodeError, ValueError) as exc:
        raise HttpError(400, f"Invalid JSON: {exc}") from exc

    return yaml.safe_dump(value, allow_unicode=True, sort_keys=False)
