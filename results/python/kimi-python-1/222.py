import os

from runtime import HttpError


def handle(args, request, response):
    p = args.get("path")
    if not isinstance(p, str) or p == "":
        raise HttpError(400, 'Argument "path" is mandatory and must be a non-empty string.')
    return os.path.dirname(p)
