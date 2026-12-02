import os

from runtime import path, virtual


def handle(args, request, response):
    folder = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    return sorted(
        virtual(os.path.join(directory, name))
        for directory, _, files in os.walk(folder)
        for name in files
        if name.endswith(".csv") and os.path.isfile(os.path.join(directory, name))
    )
