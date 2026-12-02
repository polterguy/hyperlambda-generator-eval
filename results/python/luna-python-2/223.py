import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    root = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    matches = []

    if not os.path.isdir(root):
        return matches

    for current, _, filenames in os.walk(root):
        for filename in filenames:
            real_path = os.path.join(current, filename)
            try:
                with open(real_path, "rb") as f:
                    if b"total" in f.read():
                        matches.append(virtual(real_path))
            except OSError:
                continue

    return sorted(matches)
