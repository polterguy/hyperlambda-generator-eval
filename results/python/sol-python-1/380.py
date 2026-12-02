from pathlib import Path

from runtime import HttpError, log, path


def handle(args, request, response):
    filename = args.get("file")
    if not isinstance(filename, str) or not filename:
        raise HttpError(400, "file must be a non-empty string")

    try:
        if filename in {".", ".."} or any(c in filename for c in "/\\\0"):
            raise ValueError("Invalid file name")

        workdir = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/")).resolve()
        target = (workdir / filename).resolve(strict=True)
        if not target.is_relative_to(workdir) or not target.is_file():
            raise FileNotFoundError(filename)

        return target.read_text(encoding="utf-8", newline="")
    except (OSError, ValueError, RuntimeError):
        log("error", "Could not load file", file=filename)
        raise HttpError(404, "File not found") from None
