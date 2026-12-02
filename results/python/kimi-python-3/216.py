import os
import shutil

from runtime import HttpError, path, virtual, db_path, log

SOURCE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/todo.txt"
TARGET_DIR = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/archive/"


def handle(args, request, response):
    src_real = path(SOURCE)
    dst_dir_real = path(TARGET_DIR)
    dst_real = os.path.join(dst_dir_real, "todo.txt")

    os.makedirs(dst_dir_real, exist_ok=True)

    if os.path.exists(src_real):
        shutil.move(src_real, dst_real)

    return {
        "source_exists": os.path.exists(src_real),
        "target_exists": os.path.exists(dst_real),
    }
