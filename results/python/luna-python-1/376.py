from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    files = [
        ("/modules/fine-tune-hyperlambda/generator-eval/workdir/part-1.txt", "one"),
        ("/modules/fine-tune-hyperlambda/generator-eval/workdir/part-2.txt", "two"),
        ("/modules/fine-tune-hyperlambda/generator-eval/workdir/part-3.txt", "three"),
    ]

    def save(item):
        virtual_path, contents = item
        file_path = Path(path(virtual_path))
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(contents, encoding="utf-8")

    with ThreadPoolExecutor(max_workers=3) as executor:
        list(executor.map(save, files))

    return ",".join(Path(path(virtual_path)).read_text(encoding="utf-8") for virtual_path, _ in files)
