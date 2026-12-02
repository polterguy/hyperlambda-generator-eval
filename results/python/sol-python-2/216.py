import shutil
from pathlib import Path

from runtime import HttpError, path


def handle(args, request, response):
    base = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io"
    source = Path(path(f"{base}/todo.txt"))
    target = Path(path(f"{base}/archive/todo.txt"))

    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        shutil.move(str(source), str(target))
    except FileNotFoundError as exc:
        raise HttpError(404, "Source file not found.") from exc

    return {
        "source_exists": source.exists(),
        "target_exists": target.exists(),
    }
