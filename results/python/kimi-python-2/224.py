import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    if not os.path.isdir(folder):
        raise HttpError(404, "folder not found")

    total = 0
    for root, _dirs, files in os.walk(folder):
        for fname in files:
            fpath = os.path.join(root, fname)
            try:
                with open(fpath, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
            except OSError:
                continue
            if content:
                total += content.count("\n")
                if not content.endswith("\n"):
                    total += 1

    return total
