import os
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    root = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/")

    if not os.path.isdir(root):
        raise HttpError(404, "Folder not found")

    total_lines = 0
    for dirpath, _dirnames, filenames in os.walk(root):
        for filename in filenames:
            file_path = os.path.join(dirpath, filename)
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                total_lines += len(content.splitlines())
            except OSError as exc:
                log("error", "Could not read file", file=virtual(file_path), error=str(exc))
                raise HttpError(500, "Could not read file")

    log("info", "Counted lines", folder="/modules/fine-tune-hyperlambda/generator-eval/workdir/io/", total_lines=total_lines)
    return total_lines
