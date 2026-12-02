from runtime import HttpError, path, log


def handle(args, request, response):
    filename = args.get("file")
    if not isinstance(filename, str) or not filename:
        raise HttpError(400, "Invalid file")

    if filename in (".", "..") or "/" in filename or "\\" in filename:
        raise HttpError(400, "Invalid file")

    try:
        with open(path(f"/modules/fine-tune-hyperlambda/generator-eval/workdir/{filename}"), "r", encoding="utf-8") as file:
            return file.read()
    except Exception:
        log("error", "Could not load file", file=filename)
        raise HttpError(404, "File not found")
