import os
import shutil

from runtime import path


def handle(args, request, response):
    real = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/archive/")
    if os.path.exists(real):
        shutil.rmtree(real, ignore_errors=True)
    return {"exists": os.path.exists(real)}
