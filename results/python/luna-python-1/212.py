import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = args.get("folder")
    if not isinstance(folder, str) or not folder or folder in (".", "..") or "/" in folder or "\\" in folder or "\x00" in folder:
        raise HttpError(400, "A valid folder name is required.")

    base = os.path.realpath(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"))
    candidate = os.path.realpath(os.path.join(base, folder))

    exists = (
        os.path.commonpath((base, candidate)) == base
        and os.path.isdir(candidate)
    )
    return {"exists": exists}
