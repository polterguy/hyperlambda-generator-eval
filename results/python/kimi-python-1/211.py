import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"
    real_folder = path(folder)

    results = []
    for root, _dirs, files in os.walk(real_folder):
        for filename in files:
            if filename.endswith(".csv"):
                results.append(virtual(os.path.join(root, filename)))

    results.sort()
    return results
