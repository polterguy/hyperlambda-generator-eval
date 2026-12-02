from pathlib import Path

from runtime import HttpError, path


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "Argument 'text' is required and must be a string.")

    file_path = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/payload.bin"))
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_bytes(text.encode("utf-8"))

    return file_path.read_bytes().decode("utf-8")
