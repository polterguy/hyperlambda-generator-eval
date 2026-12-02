import os
import shutil

from runtime import path


def handle(args, request, response):
    source = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/todo.txt")
    target = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/archive/todo.txt")

    shutil.move(source, target)

    return {
        "source_exists": os.path.exists(source),
        "target_exists": os.path.exists(target),
    }
