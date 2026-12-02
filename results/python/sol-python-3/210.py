import os

from runtime import path, virtual


def handle(args, request, response):
    directory = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    with os.scandir(directory) as entries:
        return sorted(
            virtual(entry.path)
            for entry in entries
            if entry.is_file(follow_symlinks=False)
        )
