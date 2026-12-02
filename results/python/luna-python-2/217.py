import os

from runtime import HttpError, path


def handle(args, request, response):
    filename = args.get("filename")
    if not isinstance(filename, str) or not filename:
        raise HttpError(400, "filename must be a non-empty string")
    if filename in {".", ".."} or "/" in filename or "\\" in filename or "\x00" in filename:
        raise HttpError(400, "filename must be a file name")

    target = path(f"/modules/fine-tune-hyperlambda/generator-eval/workdir/io/{filename}")

    if os.path.lexists(target):
        if not os.path.isfile(target) and not os.path.islink(target):
            raise HttpError(400, "filename must refer to a file")
        os.remove(target)

    return {"exists": os.path.exists(target)}
