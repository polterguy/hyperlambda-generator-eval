import os

from runtime import path


def handle(args, request, response):
    total = 0
    root = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    for directory, _, filenames in os.walk(root):
        for name in filenames:
            filename = os.path.join(directory, name)
            if os.path.isfile(filename):
                with open(filename, encoding="latin-1", newline=None) as file:
                    total += sum(1 for _ in file)
    return total
