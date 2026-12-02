import os

from runtime import HttpError, path, log

BASE_DIR = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"


def handle(args, request, response):
    filename = args.get("filename")
    if not isinstance(filename, str) or not filename.strip():
        raise HttpError(400, "Missing or invalid mandatory argument 'filename'")

    # Prevent path traversal: only a plain file name inside the base directory.
    if filename in (".", "..") or os.path.basename(filename) != filename:
        raise HttpError(400, "Invalid 'filename'")

    base_real = os.path.abspath(path(BASE_DIR))
    file_real = os.path.abspath(os.path.join(base_real, filename))

    if os.path.dirname(file_real) != base_real:
        raise HttpError(400, "Invalid 'filename'")

    if os.path.lexists(file_real):
        if os.path.isdir(file_real) and not os.path.islink(file_real):
            raise HttpError(400, "'filename' does not refer to a file")
        try:
            os.remove(file_real)
            log("info", "Deleted file", filename=filename)
        except FileNotFoundError:
            pass

    return {"exists": os.path.exists(file_real)}
