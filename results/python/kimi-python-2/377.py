import os
import time
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager

from runtime import HttpError, path, virtual, db_path, log

LOG_VIRTUAL_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/log.txt"
LOCK_NAME = "eval.log.lock"


@contextmanager
def named_lock(lock_path, timeout=30.0):
    """Exclusive lock implemented as an atomically created lock file."""
    deadline = time.monotonic() + timeout
    fd = None
    while True:
        try:
            fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode("utf-8"))
            break
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise HttpError(500, "timed out acquiring lock " + LOCK_NAME)
            time.sleep(0.01)
    try:
        yield
    finally:
        os.close(fd)
        try:
            os.remove(lock_path)
        except OSError:
            pass


def handle(args, request, response):
    log_file = path(LOG_VIRTUAL_PATH)
    workdir = os.path.dirname(log_file)
    os.makedirs(workdir, exist_ok=True)
    lock_file = os.path.join(workdir, LOCK_NAME)

    # Save an empty file.
    with open(log_file, "w", encoding="utf-8") as f:
        f.write("")

    def branch(_):
        # Only one branch at a time may load and save the file.
        with named_lock(lock_file):
            with open(log_file, "r", encoding="utf-8") as f:
                lines = f.read().splitlines()
            lines.append("entry")
            with open(log_file, "w", encoding="utf-8") as f:
                f.write("".join(line + "\n" for line in lines))

    # Five branches running in parallel.
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = [pool.submit(branch, i) for i in range(5)]
        for future in futures:
            future.result()

    with open(log_file, "r", encoding="utf-8") as f:
        count = sum(1 for line in f.read().splitlines() if line == "entry")

    return count
