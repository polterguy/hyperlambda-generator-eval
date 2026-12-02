import os

from runtime import path, virtual


def handle(args, request, response):
    root = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    return sorted(
        virtual(os.path.join(directory, filename))
        for directory, _, filenames in os.walk(root)
        for filename in filenames
        if filename.endswith(".csv")
        and os.path.isfile(os.path.join(directory, filename))
    )
