import os
import time
from concurrent.futures import ThreadPoolExecutor

from runtime import HttpError, path

WORKDIR = "/modules/fine-tune-hyperlambda/generator-eval/workdir"


def _acquire_lock(lock_path, timeout=30.0):
    """Acquire an exclusive lock by atomically creating the lock file."""
    deadline = time.monotonic() + timeout
    while True:
        try:
            fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.close(fd)
            return
        except FileExistsError:
            if time.monotonic() >= deadline:
                raise HttpError(500, "Timed out acquiring lock eval.log.lock")
            time.sleep(0.01)


def _release_lock(lock_path):
    try:
        os.unlink(lock_path)
    except FileNotFoundError:
        pass


def _append_entry(file_path, lock_path):
    """One branch: load the file, add a line, save it again, all under the lock."""
    _acquire_lock(lock_path)
    try:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except FileNotFoundError:
            content = ""
        if content and not content.endswith("\n"):
            content += "\n"
        content += "entry\n"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(content)
    finally:
        _release_lock(lock_path)


def handle(args, request, response):
    workdir = path(WORKDIR)
    os.makedirs(workdir, exist_ok=True)

    file_path = os.path.join(workdir, "log.txt")
    lock_path = os.path.join(workdir, "eval.log.lock")

    # Save an empty file.
    with open(file_path, "w", encoding="utf-8") as f:
        f.write("")

    # Remove any stale lock before starting.
    _release_lock(lock_path)

    # Run five branches in parallel; the lock ensures only one branch at a
    # time loads and saves the file, so no line is lost.
    with ThreadPoolExecutor(max_workers=5) as pool:
        futures = [pool.submit(_append_entry, file_path, lock_path) for _ in range(5)]
        for future in futures:
            future.result()

    with open(file_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    count = sum(1 for line in lines if line.strip() == "entry")

    # Clean up the lock file.
    _release_lock(lock_path)

    return count
