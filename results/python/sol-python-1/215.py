from pathlib import Path
from shutil import copyfile

from runtime import path


def handle(args, request, response):
    directory = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io"
    source = path(f"{directory}/notes.txt")
    destination = path(f"{directory}/notes-copy.txt")
    copyfile(source, destination)
    return Path(destination).read_bytes().decode("utf-8")
