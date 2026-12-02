from pathlib import Path

from runtime import HttpError, path, log


def handle(args, request, response):
    filename = args.get("file")
    if not isinstance(filename, str) or not filename:
        raise HttpError(400, "Invalid or missing file")

    try:
        directory = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/")).resolve()
        target = (directory / filename).resolve()
        if not target.is_relative_to(directory):
            raise FileNotFoundError(filename)
        return target.read_text(encoding="utf-8")
    except Exception:
        log("error", "Could not load file", file=filename)
        raise HttpError(404, "File not found")
