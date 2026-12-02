from runtime import HttpError, path, log

WORKDIR = "/modules/fine-tune-hyperlambda/generator-eval/workdir/"


def handle(args, request, response):
    file = args.get("file")
    if not isinstance(file, str) or not file:
        raise HttpError(400, "Missing or invalid argument: file")

    try:
        with open(path(WORKDIR + file), "r") as f:
            return f.read()
    except Exception:
        log("error", "Could not load file", file=file)
        raise HttpError(404, "File not found")
