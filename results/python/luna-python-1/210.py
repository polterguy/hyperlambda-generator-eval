import os

from runtime import HttpError, path, virtual


def handle(args, request, response):
    folder = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"
    real_folder = path(folder)

    if not os.path.isdir(real_folder):
        raise HttpError(404, "Folder not found")

    return sorted(
        virtual(os.path.join(real_folder, entry.name))
        for entry in os.scandir(real_folder)
        if entry.is_file()
    )
