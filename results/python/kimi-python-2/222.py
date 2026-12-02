import posixpath

from runtime import HttpError


def handle(args, request, response):
    if "path" not in args:
        raise HttpError(400, "missing mandatory argument: path")
    p = args["path"]
    if not isinstance(p, str):
        raise HttpError(400, "argument 'path' must be a string")
    return posixpath.dirname(p)
