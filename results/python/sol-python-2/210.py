import os

from runtime import path, virtual


def handle(args, request, response):
    folder = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    with os.scandir(folder) as entries:
        return sorted(
            virtual(entry.path)
            for entry in entries
            if entry.is_file(follow_symlinks=False)
        )
