import os
from concurrent.futures import ThreadPoolExecutor

from runtime import HttpError, path, virtual, db_path, log


def _write_file(virtual_path, content):
    real = path(virtual_path)
    os.makedirs(os.path.dirname(real), exist_ok=True)
    with open(real, "w", encoding="utf-8") as f:
        f.write(content)


def handle(args, request, response):
    base = "/modules/fine-tune-hyperlambda/generator-eval/workdir"
    jobs = [
        (f"{base}/part-1.txt", "one"),
        (f"{base}/part-2.txt", "two"),
        (f"{base}/part-3.txt", "three"),
    ]

    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(_write_file, p, c) for p, c in jobs]
        for future in futures:
            future.result()

    contents = []
    for p, _ in jobs:
        with open(path(p), "r", encoding="utf-8") as f:
            contents.append(f.read())

    return ",".join(contents)
