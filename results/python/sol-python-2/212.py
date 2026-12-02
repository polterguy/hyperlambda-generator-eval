import os

from runtime import HttpError, path


def handle(args, request, response):
    folder = args.get("folder")
    if (
        not isinstance(folder, str)
        or folder in ("", ".", "..")
        or any(char in folder for char in ("/", "\\", "\x00"))
    ):
        raise HttpError(400, "folder must be a single subfolder name")

    base = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    candidate = os.path.join(base, folder)
    return {"exists": os.path.isdir(candidate) and not os.path.islink(candidate)}
