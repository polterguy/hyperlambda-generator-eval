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
        else:
            shutil.rmtree(archive)
    except FileNotFoundError:
        pass

    return {"exists": os.path.lexists(archive)}
