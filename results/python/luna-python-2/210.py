import os

from runtime import HttpError, path, virtual


def handle(args, request, response):
    folder = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")

    if not os.path.isdir(folder):
        raise HttpError(404, "Folder not found")

    files = [
        virtual(entry.path)
        for entry in os.scandir(folder)
        if entry.is_file()
    ]
    return sorted(files)
