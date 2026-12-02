import os
import shutil

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/archive/")

    if os.path.islink(folder):
        os.unlink(folder)
    elif os.path.isdir(folder):
        shutil.rmtree(folder)
    elif os.path.exists(folder):
        os.remove(folder)

    return {"exists": os.path.exists(folder)}
