import os

from runtime import HttpError, path


def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str) or not name:
        raise HttpError(400, "A non-empty string argument 'name' is required.")
    if name in {".", ".."} or "/" in name or "\\" in name:
        raise HttpError(400, "The 'name' argument must be a single folder name.")

    folder = path(f"/modules/fine-tune-hyperlambda/generator-eval/workdir/io/{name}/")
    os.makedirs(folder, exist_ok=True)
    return {"exists": os.path.isdir(folder)}
