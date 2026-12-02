import hashlib
import shutil

from runtime import path


def handle(args, request, response):
    directory = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io"
    source = path(f"{directory}/customers.csv")
    destination = path(f"{directory}/customers-copy.csv")

    with open(source, "rb") as source_stream, open(destination, "wb") as copy_stream:
        shutil.copyfileobj(source_stream, copy_stream)

    with open(destination, "rb") as copy_stream:
        return {"hash": hashlib.file_digest(copy_stream, "sha256").hexdigest()}
