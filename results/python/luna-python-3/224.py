from pathlib import Path

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    root = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"))
    if not root.is_dir():
        raise HttpError(404, "Folder not found")

    total = 0
    for file_path in root.rglob("*"):
        if file_path.is_file():
            with file_path.open("r", encoding="utf-8", errors="replace") as file:
                total += sum(1 for _ in file)

    return total
