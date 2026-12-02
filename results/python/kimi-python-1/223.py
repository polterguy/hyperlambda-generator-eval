import os
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    matches = []
    for root, _dirs, files in os.walk(folder):
        for filename in files:
            real = os.path.join(root, filename)
            try:
                with open(real, "rb") as f:
                    data = f.read()
            except OSError:
                continue
            if b"total" in data:
                matches.append(virtual(real))
    return matches
