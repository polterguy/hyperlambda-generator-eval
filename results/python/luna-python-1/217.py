import os

from runtime import HttpError, path


def handle(args, request, response):
    filename = args.get("filename")
    if not isinstance(filename, str) or not filename or filename in (".", "..") or "/" in filename or "\\" in filename:
        raise HttpError(400, "filename must be a file name")

    target = os.path.join(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"), filename)
    if os.path.lexists(target):
        if os.path.isdir(target) and not os.path.islink(target):
            raise HttpError(400, "filename must refer to a file")
        os.remove(target)

    return {"exists": os.path.lexists(target)}
