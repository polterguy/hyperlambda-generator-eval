import os
import shutil

from runtime import path


def handle(args, request, response):
    archive = os.path.normpath(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/archive/")
    )
    try:
        if os.path.islink(archive):
            os.unlink(archive)
        elif os.path.isdir(archive):
            shutil.rmtree(archive)
    except FileNotFoundError:
        if os.path.lexists(archive):
            raise

    return {"exists": os.path.lexists(archive)}
