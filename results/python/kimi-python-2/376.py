import os
from concurrent.futures import ThreadPoolExecutor

from runtime import HttpError, path, virtual, db_path, log

FILES = [
    ("/modules/fine-tune-hyperlambda/generator-eval/workdir/part-1.txt", "one"),
    ("/modules/fine-tune-hyperlambda/generator-eval/workdir/part-2.txt", "two"),
    ("/modules/fine-tune-hyperlambda/generator-eval/workdir/part-3.txt", "three"),
]


def _write_file(item):
    virtual_path, content = item
    real_path = path(virtual_path)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    with open(real_path, "w", encoding="utf-8") as f:
        f.write(content)


def handle(args, request, response):
    # Three parallel branches, one file per branch.
    with ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(_write_file, item) for item in FILES]
        for future in futures:
            future.result()

    # After all three are done, load the files in order.
    contents = []
    for virtual_path, _ in FILES:
        with open(path(virtual_path), "r", encoding="utf-8") as f:
            contents.append(f.read())

    return ",".join(contents)
