import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    if not os.path.isdir(folder):
        return []

    files = []
    for root, _, names in os.walk(folder):
        for name in names:
            if name.endswith(".csv"):
                files.append(virtual(os.path.join(root, name)))

    return sorted(files)
