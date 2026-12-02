import os
import shutil

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    source = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/todo.txt")
    target_dir = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/archive")
    target = os.path.join(target_dir, "todo.txt")

    if os.path.isfile(source):
        os.makedirs(target_dir, exist_ok=True)
        shutil.move(source, target)

    return {
        "source_exists": os.path.exists(source),
        "target_exists": os.path.exists(target),
    }
