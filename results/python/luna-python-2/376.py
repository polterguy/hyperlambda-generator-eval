from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir"))
    files = [
        (folder / "part-1.txt", "one"),
        (folder / "part-2.txt", "two"),
        (folder / "part-3.txt", "three"),
    ]

    folder.mkdir(parents=True, exist_ok=True)

    def write_file(item):
        file_path, contents = item
        file_path.write_text(contents, encoding="utf-8")

    with ThreadPoolExecutor(max_workers=3) as executor:
        list(executor.map(write_file, files))

    return ",".join(file_path.read_text(encoding="utf-8") for file_path, _ in files)
