from pathlib import Path

from runtime import HttpError, log, path


def handle(args, request, response):
    filename = args.get("file")
    if not isinstance(filename, str) or not filename:
        raise HttpError(400, "file must be a non-empty string")

    try:
        root = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/")).resolve()
        relative = Path(filename)
        if relative.is_absolute():
            raise ValueError("Expected a relative filename")

        target = (root / relative).resolve(strict=True)
        if not target.is_relative_to(root) or not target.is_file():
            raise FileNotFoundError(filename)

        with target.open("r", encoding="utf-8", newline="") as source:
            return source.read()
    except (OSError, ValueError, RuntimeError):
        log("error", "Could not load file", file=filename)
        raise HttpError(404, "File not found") from None
