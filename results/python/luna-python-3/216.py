import shutil
from pathlib import Path

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    source = Path(path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/todo.txt"
    ))
    target_dir = Path(path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/archive/"
    ))
    target = target_dir / source.name

    if source.exists():
        target_dir.mkdir(parents=True, exist_ok=True)
        shutil.move(str(source), str(target))

    return {
        "source_exists": source.exists(),
        "target_exists": target.exists(),
    }
