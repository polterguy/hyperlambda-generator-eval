from posixpath import dirname

from runtime import HttpError


def handle(args, request, response):
    file_path = args.get("path")
    if not isinstance(file_path, str) or not file_path or "\x00" in file_path:
        raise HttpError(400, "path must be a non-empty file path string")
    return dirname(file_path)
