import os

from runtime import HttpError, path


def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str) or not name or name in {".", ".."} or "/" in name or "\\" in name or "\x00" in name:
        raise HttpError(400, "name must be a valid folder name")

    folder = path(f"/modules/fine-tune-hyperlambda/generator-eval/workdir/io/{name}")
    os.makedirs(folder, exist_ok=True)
    return {"exists": os.path.isdir(folder)}
