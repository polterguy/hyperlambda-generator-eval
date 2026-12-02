import os

from runtime import HttpError, path, virtual


def handle(args, request, response):
    folder = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    try:
        entries = os.listdir(folder)
    except FileNotFoundError:
        raise HttpError(404, "Folder not found")
    except NotADirectoryError:
        raise HttpError(404, "Folder not found")

    return [
        virtual(os.path.join(folder, name))
        for name in entries
        if os.path.isfile(os.path.join(folder, name))
    ]
