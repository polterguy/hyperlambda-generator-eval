import os

from runtime import path, virtual


def _contains_total(filename):
    needle = b"total"
    tail = b""
    with open(filename, "rb") as stream:
        while chunk := stream.read(65536):
            block = tail + chunk
            if needle in block:
                return True
            tail = block[-(len(needle) - 1):]
    return False


def handle(args, request, response):
    root = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    matches = []
    for directory, _, filenames in os.walk(root):
        for filename in filenames:
            full_path = os.path.join(directory, filename)
            if not os.path.islink(full_path) and os.path.isfile(full_path):
                if _contains_total(full_path):
                    matches.append(virtual(full_path))
    return sorted(matches)
