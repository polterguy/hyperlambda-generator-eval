from pathlib import Path

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    source = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/notes.txt"))
    destination = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/notes-copy.txt"))

    destination.write_bytes(source.read_bytes())
    return destination.read_text()
