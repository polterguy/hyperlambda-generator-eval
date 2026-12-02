import os

from runtime import HttpError, path


def handle(args, request, response):
    folder = args.get("folder")
    if not isinstance(folder, str) or not folder or folder in {".", ".."}:
        raise HttpError(400, "A valid folder name is required.")
    if "/" in folder or "\\" in folder:
        raise HttpError(400, "Folder must be a subfolder name.")

    base = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    return {"exists": os.path.isdir(os.path.join(base, folder))}
