import os

from runtime import HttpError


def handle(args, request, response):
    value = args.get("path")
    if not isinstance(value, str) or not value:
        raise HttpError(400, '"path" must be a non-empty string')

    return os.path.dirname(value)
