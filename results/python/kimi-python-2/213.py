import os

from runtime import HttpError, path


def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str) or name == "":
        raise HttpError(400, "Missing or invalid mandatory argument 'name'")

    folder = path(f"/modules/fine-tune-hyperlambda/generator-eval/workdir/io/{name}/")
    os.makedirs(folder, exist_ok=True)

    return {"exists": os.path.isdir(folder)}
