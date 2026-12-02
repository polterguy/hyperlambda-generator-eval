import os
from runtime import path, virtual


def handle(args, request, response):
    real_dir = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    folders = []
    for entry in sorted(os.listdir(real_dir)):
        full = os.path.join(real_dir, entry)
        if os.path.isdir(full):
            folders.append(virtual(full))
    return folders
