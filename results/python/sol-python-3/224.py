import os

from runtime import path


def handle(args, request, response):
    root = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    total = 0
    for directory, _, filenames in os.walk(root):
        for filename in filenames:
            with open(os.path.join(directory, filename), encoding="utf-8", errors="replace") as file:
                total += sum(1 for _ in file)
    return total
