import os

from runtime import HttpError, path, virtual


def handle(args, request, response):
    folder = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"
    real_folder = path(folder)

    if not os.path.isdir(real_folder):
        raise HttpError(404, f"Folder not found: {folder}")

    result = []
    with os.scandir(real_folder) as entries:
        for entry in entries:
            if entry.is_dir():
                result.append(virtual(entry.path))

    result.sort()
    return result
