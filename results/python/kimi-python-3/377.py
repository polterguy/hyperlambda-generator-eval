import os
import fcntl
from concurrent.futures import ThreadPoolExecutor

from runtime import HttpError, path, virtual, db_path, log


LOG_FILE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/log.txt"
LOCK_NAME = "eval.log.lock"


def handle(args, request, response):
    real_path = path(LOG_FILE)
    directory = os.path.dirname(real_path)
    os.makedirs(directory, exist_ok=True)

    # Save an empty file.
    with open(real_path, "w", encoding="utf-8") as f:
        f.write("")

    lock_path = os.path.join(directory, LOCK_NAME)
    with open(lock_path, "a", encoding="utf-8"):
        pass

    def branch(_index):
        # Only one branch at a time may load and save the file.
        with open(lock_path, "r") as lock_file:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
            try:
                # Load the file.
                with open(real_path, "r", encoding="utf-8") as f:
                    content = f.read()
                # Add one line holding "entry".
                if content and not content.endswith("\n"):
                    content += "\n"
                content += "entry\n"
                # Save the file again.
                with open(real_path, "w", encoding="utf-8") as f:
                    f.write(content)
            finally:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)

    # Run five branches in parallel.
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(branch, i) for i in range(5)]
        for future in futures:
            future.result()

    # Count the lines holding "entry".
    count = 0
    with open(real_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip() == "entry":
                count += 1

    return count
