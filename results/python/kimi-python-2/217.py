import os

from runtime import HttpError, path, virtual, db_path, log

BASE_DIR = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"


def handle(args, request, response):
    filename = args.get("filename")
    if not isinstance(filename, str) or not filename:
        raise HttpError(400, "Missing or invalid mandatory argument 'filename'")

    base = os.path.realpath(path(BASE_DIR))
    full = os.path.realpath(os.path.join(base, filename))

    # Guard against path traversal outside the base directory.
    if full != base and not full.startswith(base + os.sep):
        raise HttpError(400, "Invalid filename")

    if os.path.lexists(full):
        if os.path.isdir(full) and not os.path.islink(full):
            raise HttpError(400, "Path is a directory, not a file")
        try:
            os.remove(full)
        except OSError as exc:
            log("error", "Failed to delete file", filename=filename, error=str(exc))
            raise HttpError(500, "Could not delete file")

    return {"exists": os.path.exists(full)}
