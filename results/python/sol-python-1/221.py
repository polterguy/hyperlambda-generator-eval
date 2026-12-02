import hashlib
import shutil

from runtime import path


def handle(args, request, response):
    directory = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io"
    source_path = path(f"{directory}/customers.csv")
    copy_path = path(f"{directory}/customers-copy.csv")

    with open(source_path, "rb") as source, open(copy_path, "wb") as destination:
        shutil.copyfileobj(source, destination)

    with open(copy_path, "rb") as copied_file:
        return {"hash": hashlib.file_digest(copied_file, "sha256").hexdigest()}
