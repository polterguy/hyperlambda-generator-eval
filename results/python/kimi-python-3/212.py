import os

from runtime import HttpError, path

BASE_FOLDER = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"


def handle(args, request, response):
    folder = args.get("folder")
    if folder is None:
        raise HttpError(400, "Missing mandatory argument 'folder'.")
    if not isinstance(folder, str) or not folder.strip():
        raise HttpError(400, "Argument 'folder' must be a non-empty string.")
    if (
        folder in (".", "..")
        or "/" in folder
        or "\\" in folder
        or "\0" in folder
    ):
        raise HttpError(400, "Argument 'folder' must be a plain subfolder name.")

    target = os.path.join(path(BASE_FOLDER), folder)
    return {"exists": os.path.isdir(target)}
