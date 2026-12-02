import os

from runtime import HttpError, path, virtual


def handle(args, request, response):
    root_virtual = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"
    root = path(root_virtual)

    if not os.path.isdir(root):
        raise HttpError(404, f"Folder not found: {root_virtual}")

    needle = b"total"
    matches = []

    for dirpath, _dirnames, filenames in os.walk(root):
        for filename in filenames:
            real = os.path.join(dirpath, filename)
            if not os.path.isfile(real):
                continue
            try:
                with open(real, "rb") as f:
                    data = f.read()
            except OSError:
                continue
            if needle in data:
                matches.append(virtual(real))

    matches.sort()
    return matches
