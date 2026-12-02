import os
import shutil

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    source_virtual = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/todo.txt"
    target_dir_virtual = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/archive/"
    target_virtual = target_dir_virtual + "todo.txt"

    source_real = path(source_virtual)
    target_dir_real = path(target_dir_virtual)
    target_real = path(target_virtual)

    if not os.path.isfile(source_real):
        raise HttpError(404, "Source file does not exist: " + source_virtual)

    os.makedirs(target_dir_real, exist_ok=True)
    shutil.move(source_real, target_real)

    log("info", "File moved", source=source_virtual, target=target_virtual)

    return {
        "source_exists": os.path.exists(source_real),
        "target_exists": os.path.exists(target_real),
    }
