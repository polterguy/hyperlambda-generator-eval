import os

from runtime import HttpError, path, log

WORKDIR = "/modules/fine-tune-hyperlambda/generator-eval/workdir/"


def handle(args, request, response):
    file_name = args.get("file")
    if not isinstance(file_name, str) or not file_name:
        raise HttpError(400, "Missing or invalid argument 'file'")

    file_path = path(os.path.join(WORKDIR, file_name))

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
    except Exception:
        log("error", "Could not load file", file=file_name)
        raise HttpError(404, "File not found")

    return content
