import os

from runtime import path


def handle(args, request, response):
    root = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    total = 0
    for dirpath, _dirnames, filenames in os.walk(root):
        for filename in filenames:
            file_path = os.path.join(dirpath, filename)
            with open(file_path, "rb") as f:
                total += sum(1 for _ in f)
    return total
