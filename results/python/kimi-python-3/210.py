import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"
    real_folder = path(folder)

    if not os.path.isdir(real_folder):
        raise HttpError(404, "Folder not found: " + folder)

    files = []
    for entry in sorted(os.listdir(real_folder)):
        real_entry = os.path.join(real_folder, entry)
        if os.path.isfile(real_entry):
            files.append(virtual(real_entry))

    return files
