import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder_virtual = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"
    folder_real = path(folder_virtual)

    if not os.path.isdir(folder_real):
        raise HttpError(404, "Folder not found: " + folder_virtual)

    matches = []
    for root, _dirs, files in os.walk(folder_real):
        for filename in files:
            real_file = os.path.join(root, filename)
            try:
                with open(real_file, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
            except OSError:
                continue
            if "total" in content:
                matches.append(virtual(real_file))

    matches.sort()
    return matches
