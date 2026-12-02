from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from runtime import path


def handle(args, request, response):
    folder = "/modules/fine-tune-hyperlambda/generator-eval/workdir"
    files = [
        Path(path(f"{folder}/part-{number}.txt"))
        for number in range(1, 4)
    ]
    for file in files:
        file.parent.mkdir(parents=True, exist_ok=True)

    with ThreadPoolExecutor(max_workers=3) as executor:
        writes = [
            executor.submit(file.write_text, text, encoding="utf-8")
            for file, text in zip(files, ("one", "two", "three"))
        ]
        for write in writes:
            write.result()

    return ",".join(file.read_text(encoding="utf-8") for file in files)
