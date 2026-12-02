import hashlib
import os
import shutil

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    source_virtual = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/customers.csv"
    copy_virtual = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/customers-copy.csv"

    source_real = path(source_virtual)
    copy_real = path(copy_virtual)

    if not os.path.isfile(source_real):
        raise HttpError(404, "Source file not found: " + source_virtual)

    # Open the source file as a stream and save that stream as the copy file.
    with open(source_real, "rb") as source_stream:
        with open(copy_real, "wb") as copy_stream:
            shutil.copyfileobj(source_stream, copy_stream)

    # Load the copy and compute the SHA-256 hash of its content.
    sha256 = hashlib.sha256()
    with open(copy_real, "rb") as copy_stream:
        for chunk in iter(lambda: copy_stream.read(65536), b""):
            sha256.update(chunk)

    log("info", "Copied file and computed hash", source=source_virtual, copy=copy_virtual)

    return {"hash": sha256.hexdigest()}
