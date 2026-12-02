import os
import shutil

from runtime import HttpError, path, virtual, db_path, log

SOURCE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/todo.txt"
TARGET_DIR = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/archive/"


def handle(args, request, response):
    src_real = path(SOURCE)
    dst_dir_real = path(TARGET_DIR)
    dst_real = os.path.join(dst_dir_real, os.path.basename(src_real))

    os.makedirs(dst_dir_real, exist_ok=True)

    if os.path.exists(src_real):
        shutil.move(src_real, dst_real)
        log("info", "Moved file", source=SOURCE, target=virtual(dst_real))
    elif not os.path.exists(dst_real):
        raise HttpError(404, "Source file not found: " + SOURCE)

    return {
        "source_exists": os.path.exists(src_real),
        "target_exists": os.path.exists(dst_real),
    }
