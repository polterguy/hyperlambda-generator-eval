import os
import shutil

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    target = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/archive/")

    if os.path.islink(target):
        os.unlink(target)
    elif os.path.isdir(target):
        shutil.rmtree(target)
    elif os.path.exists(target):
        os.remove(target)

    return {"exists": os.path.exists(target)}
