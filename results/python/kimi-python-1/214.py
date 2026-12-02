import os
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"
    real_folder = path(folder)

    if not os.path.isdir(real_folder):
        raise HttpError(404, "Folder not found: " + folder)

    folders = []
    with os.scandir(real_folder) as entries:
        for entry in entries:
            if entry.is_dir():
                folders.append(virtual(entry.path))

    folders.sort()
    return folders
