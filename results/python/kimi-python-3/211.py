import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"
    real_folder = path(folder)

    if not os.path.isdir(real_folder):
        raise HttpError(404, f"Folder not found: {folder}")

    result = []
    for root, _dirs, files in os.walk(real_folder):
        for name in files:
            if name.endswith(".csv"):
                result.append(virtual(os.path.join(root, name)))

    result.sort()
    return result
