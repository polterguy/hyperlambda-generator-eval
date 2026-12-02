import os

from runtime import path, virtual


def contains_total(filename):
    needle = b"total"
    tail = b""
    with open(filename, "rb") as stream:
        while chunk := stream.read(65536):
            data = tail + chunk
            if needle in data:
                return True
            tail = data[-(len(needle) - 1):]
    return False


def handle(args, request, response):
    root = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")
    matches = []

    def scan(directory):
        with os.scandir(directory) as entries:
            for entry in entries:
                if entry.is_dir(follow_symlinks=False):
                    yield entry.path
                elif entry.is_file(follow_symlinks=False) and contains_total(entry.path):
                    matches.append(virtual(entry.path))

    pending = [root]
    while pending:
        pending.extend(scan(pending.pop()))

    return sorted(matches)
