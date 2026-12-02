from pathlib import Path

from runtime import HttpError, path, log


def handle(args, request, response):
    filename = args.get("file")
    if not isinstance(filename, str) or not filename:
        raise HttpError(400, "A non-empty string argument 'file' is required")

    # Accept a file name, not a path.
    if filename in (".", "..") or "/" in filename or "\\" in filename:
        raise HttpError(400, "Invalid file name")

    try:
        file_path = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/")) / filename
        return file_path.read_text(encoding="utf-8")
    except Exception:
        log("error", "Could not load file", file=filename)
        raise HttpError(404, "File not found")
