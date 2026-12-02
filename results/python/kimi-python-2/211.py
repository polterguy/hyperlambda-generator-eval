import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")

    if not os.path.isdir(folder):
        raise HttpError(404, "Folder not found: /modules/fine-tune-hyperlambda/generator-eval/workdir/io/")

    csv_files = []
    for root, dirs, files in os.walk(folder):
        for name in files:
            if name.endswith(".csv"):
                csv_files.append(virtual(os.path.join(root, name)))

    csv_files.sort()
    return csv_files
