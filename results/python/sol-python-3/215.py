import shutil
from pathlib import Path

from runtime import path


def handle(args, request, response):
    directory = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io"
    source = path(f"{directory}/notes.txt")
    destination = path(f"{directory}/notes-copy.txt")
    shutil.copyfile(source, destination)
    return Path(destination).read_text(encoding="utf-8", newline="")
