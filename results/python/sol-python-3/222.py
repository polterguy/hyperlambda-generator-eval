import posixpath

from runtime import HttpError


def handle(args, request, response):
    file_path = args.get("path")
    if not isinstance(file_path, str):
        raise HttpError(400, "'path' is required and must be a string.")
    return posixpath.dirname(file_path)
