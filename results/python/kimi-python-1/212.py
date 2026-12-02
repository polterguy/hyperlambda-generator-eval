import os

from runtime import HttpError, path

BASE_FOLDER = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"


def handle(args, request, response):
    folder = args.get("folder")
    if not isinstance(folder, str) or not folder:
        raise HttpError(400, "Missing or invalid mandatory argument 'folder'")

    # The argument must be a plain subfolder name, not a path.
    if "/" in folder or "\\" in folder or folder in (".", ".."):
        raise HttpError(400, "Invalid folder name")

    real_path = path(os.path.join(BASE_FOLDER, folder))
    return {"exists": os.path.isdir(real_path)}
