from runtime import HttpError
import posixpath


def handle(args, request, response):
    value = args.get("path")
    if not isinstance(value, str) or not value:
        raise HttpError(400, "A non-empty string path is required")
    return posixpath.dirname(value)
