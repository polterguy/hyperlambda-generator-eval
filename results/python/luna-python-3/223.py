from pathlib import Path

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    root = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/"))
    if not root.is_dir():
        return []

    matches = []
    for file_path in root.rglob("*"):
        if not file_path.is_file():
            continue
        try:
            if "total" in file_path.read_text(encoding="utf-8", errors="ignore"):
                matches.append(virtual(str(file_path)))
        except OSError:
            continue

    return sorted(matches)
