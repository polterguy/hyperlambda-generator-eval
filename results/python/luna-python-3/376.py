from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = path("/modules/fine-tune-hyperlambda/generator-eval/workdir")
    files = [
        (Path(folder) / "part-1.txt", "one"),
        (Path(folder) / "part-2.txt", "two"),
        (Path(folder) / "part-3.txt", "three"),
    ]

    Path(folder).mkdir(parents=True, exist_ok=True)

    def write_file(item):
        file_path, content = item
        file_path.write_text(content, encoding="utf-8")

    with ThreadPoolExecutor(max_workers=3) as executor:
        list(executor.map(write_file, files))

    return ",".join(file_path.read_text(encoding="utf-8") for file_path, _ in files)
