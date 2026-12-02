import concurrent.futures
import fcntl
import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    workdir = path("/modules/fine-tune-hyperlambda/generator-eval/workdir")
    os.makedirs(workdir, exist_ok=True)

    log_path = os.path.join(workdir, "log.txt")
    lock_path = os.path.join(workdir, "eval.log.lock")

    with open(log_path, "w", encoding="utf-8"):
        pass

    def append_entry():
        with open(lock_path, "a+", encoding="utf-8") as lock_file:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
            try:
                with open(log_path, "r", encoding="utf-8") as log_file:
                    contents = log_file.read()
                with open(log_path, "w", encoding="utf-8") as log_file:
                    log_file.write(contents)
                    if contents and not contents.endswith("\n"):
                        log_file.write("\n")
                    log_file.write("entry\n")
            finally:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)

    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(append_entry) for _ in range(5)]
        for future in futures:
            future.result()

    with open(log_path, "r", encoding="utf-8") as log_file:
        return sum(1 for line in log_file if line.rstrip("\r\n") == "entry")
