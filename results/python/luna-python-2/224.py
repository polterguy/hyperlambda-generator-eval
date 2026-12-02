import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    root = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    total = 0

    for directory, _, filenames in os.walk(root):
        for filename in filenames:
            file_path = os.path.join(directory, filename)
            with open(file_path, "r", encoding="utf-8", errors="replace", newline=None) as file:
                total += sum(1 for _ in file)

    return total
