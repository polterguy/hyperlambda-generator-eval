import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    root = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    if not os.path.isdir(root):
        raise HttpError(404, "Folder not found")

    matches = []
    for current, _, filenames in os.walk(root):
        for filename in filenames:
            real_path = os.path.join(current, filename)
            try:
                with open(real_path, "rb") as file:
                    if b"total" in file.read():
                        matches.append(virtual(real_path))
            except OSError:
                continue

    return sorted(matches)
