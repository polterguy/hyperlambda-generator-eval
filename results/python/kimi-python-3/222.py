import os

from runtime import HttpError


def handle(args, request, response):
    p = args.get("path")
    if p is None:
        raise HttpError(400, "Missing mandatory argument: path")
    if not isinstance(p, str):
        raise HttpError(400, "Argument 'path' must be a string")

    return os.path.dirname(p)
