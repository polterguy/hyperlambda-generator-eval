import os
import shutil

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    target = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/archive/")

    if os.path.isdir(target):
        shutil.rmtree(target)
    elif os.path.exists(target):
        os.remove(target)

    exists = os.path.exists(target)
    log("info", "Deleted archive folder", path="/modules/fine-tune-hyperlambda/generator-eval/workdir/io/archive/", exists=exists)

    return {"exists": exists}
