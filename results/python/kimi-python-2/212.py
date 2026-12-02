import os

from runtime import HttpError, path, virtual, db_path, log

BASE_FOLDER = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"


def handle(args, request, response):
    folder = args.get("folder")
    if not isinstance(folder, str) or not folder.strip():
        raise HttpError(400, "Missing or invalid mandatory argument 'folder': must be a non-empty string.")

    # Prevent path traversal: only a plain subfolder name is allowed.
    if folder in (".", "..") or "/" in folder or "\\" in folder:
        raise HttpError(400, "Invalid 'folder': must be a folder name without path separators.")

    base_real = path(BASE_FOLDER)
    target = os.path.join(base_real, folder)

    exists = os.path.isdir(target)
    log("info", "Checked subfolder existence", folder=folder, exists=exists)

    return {"exists": exists}
