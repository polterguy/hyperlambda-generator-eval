from runtime import HttpError, path, log


def handle(args, request, response):
    file = args.get("file")
    if not isinstance(file, str) or not file:
        raise HttpError(400, "Missing or invalid argument: file")

    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/" + file)
    try:
        with open(real_path, "r") as f:
            return f.read()
    except Exception:
        log("error", "Could not load file", file=file)
        raise HttpError(404, "File not found")
