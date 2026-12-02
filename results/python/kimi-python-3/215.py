import os
import shutil

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    src = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/notes.txt")
    dst = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/notes-copy.txt")

    if not os.path.isfile(src):
        raise HttpError(404, "Source file notes.txt not found")

    shutil.copyfile(src, dst)

    with open(dst, "r", encoding="utf-8") as f:
        content = f.read()

    response.headers["Content-Type"] = "text/plain; charset=utf-8"
    return content
