import shutil

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    source_virtual = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/notes.txt"
    dest_virtual = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/notes-copy.txt"

    source_real = path(source_virtual)
    dest_real = path(dest_virtual)

    try:
        shutil.copyfile(source_real, dest_real)
    except FileNotFoundError:
        raise HttpError(404, f"Source file not found: {source_virtual}")
    except OSError as exc:
        raise HttpError(400, f"Could not copy file: {exc}")

    try:
        with open(dest_real, "r", encoding="utf-8") as f:
            content = f.read()
    except OSError as exc:
        raise HttpError(400, f"Could not read copied file: {exc}")

    return content
