import os
import stat
from contextlib import closing

from runtime import path, virtual


ROOT = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"
NEEDLE = b"total"
CHUNK_SIZE = 65536


def contains_text(filename):
    fd = os.open(filename, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            return False
        tail = b""
        while chunk := os.read(fd, CHUNK_SIZE):
            data = tail + chunk
            if NEEDLE in data:
                return True
            tail = data[-(len(NEEDLE) - 1):]
        return False
    finally:
        os.close(fd)


def handle(args, request, response):
    matches = []
    for directory, _, filenames in os.walk(path(ROOT), followlinks=False):
        for name in filenames:
            filename = os.path.join(directory, name)
            if stat.S_ISREG(os.lstat(filename).st_mode) and contains_text(filename):
                matches.append(virtual(filename))
    return sorted(matches)
