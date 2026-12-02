import os

from runtime import path, virtual


def handle(args, request, response):
    folder = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    return sorted(
        virtual(entry.path)
        for entry in os.scandir(folder)
        if entry.is_dir()
    )
