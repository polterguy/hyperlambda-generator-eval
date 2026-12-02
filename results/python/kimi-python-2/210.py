import os
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"
    real_folder = path(folder)
    if not os.path.isdir(real_folder):
        raise HttpError(404, "Folder not found: " + folder)
    result = []
    for entry in sorted(os.listdir(real_folder)):
        full = os.path.join(real_folder, entry)
        if os.path.isfile(full):
            result.append(virtual(full))
    return result
