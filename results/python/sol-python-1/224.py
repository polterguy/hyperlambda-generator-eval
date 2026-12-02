import os

from runtime import path


def _raise_walk_error(error):
    raise error


def handle(args, request, response):
    root = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    total = 0
    for directory, _, filenames in os.walk(root, onerror=_raise_walk_error):
        for filename in filenames:
            file_path = os.path.join(directory, filename)
            if os.path.isfile(file_path):
                with open(file_path, "r", encoding="latin-1", newline=None) as file:
                    total += sum(1 for _ in file)
    return total
