from concurrent.futures import ThreadPoolExecutor
import fcntl
import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    filename = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/log.txt")
    lockname = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/eval.log.lock")
    os.makedirs(os.path.dirname(filename), exist_ok=True)

    with open(filename, "w", encoding="utf-8"):
        pass

    def append_entry():
        with open(lockname, "a", encoding="utf-8") as lockfile:
            fcntl.flock(lockfile.fileno(), fcntl.LOCK_EX)
            try:
                with open(filename, "r", encoding="utf-8") as logfile:
                    contents = logfile.read()
                with open(filename, "w", encoding="utf-8") as logfile:
                    logfile.write(contents + "entry\n")
            finally:
                fcntl.flock(lockfile.fileno(), fcntl.LOCK_UN)

    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(append_entry) for _ in range(5)]
        for future in futures:
            future.result()

    with open(filename, "r", encoding="utf-8") as logfile:
        return sum(line.rstrip("\r\n") == "entry" for line in logfile)
