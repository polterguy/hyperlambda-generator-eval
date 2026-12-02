import os
import shutil

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    folder = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/archive/")
    if os.path.exists(folder):
        shutil.rmtree(folder)
    return {"exists": os.path.exists(folder)}
