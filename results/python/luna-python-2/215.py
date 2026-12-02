from pathlib import Path

from runtime import HttpError, path


def handle(args, request, response):
    source = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/notes.txt"))
    destination = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/notes-copy.txt"))

    if not source.is_file():
        raise HttpError(404, "Source file not found")

    destination.write_bytes(source.read_bytes())
    return destination.read_text(encoding="utf-8")
