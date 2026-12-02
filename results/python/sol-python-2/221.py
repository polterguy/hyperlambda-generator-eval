import hashlib
import shutil

from runtime import path


def handle(args, request, response):
    source_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/customers.csv")
    copy_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/customers-copy.csv")

    with open(source_path, "rb") as source, open(copy_path, "wb") as destination:
        shutil.copyfileobj(source, destination)

    with open(copy_path, "rb") as copied:
        return {"hash": hashlib.file_digest(copied, "sha256").hexdigest()}
