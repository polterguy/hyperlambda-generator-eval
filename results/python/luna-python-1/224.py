from pathlib import Path

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"))
    return sum(len(file.read_text(encoding="utf-8").splitlines()) for file in folder.rglob("*") if file.is_file())
