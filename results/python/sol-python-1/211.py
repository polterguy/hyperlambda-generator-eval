import os

from runtime import path, virtual


def handle(args, request, response):
    root = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    return sorted(
        virtual(file_path)
        for directory, _, names in os.walk(root)
        for name in names
        if name.endswith(".csv")
        and os.path.isfile(file_path := os.path.join(directory, name))
    )
