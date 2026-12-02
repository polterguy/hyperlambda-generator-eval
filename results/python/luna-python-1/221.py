from runtime import HttpError, path, virtual, db_path, log
import hashlib


def handle(args, request, response):
    source = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/customers.csv")
    destination = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/customers-copy.csv")

    with open(source, "rb") as src, open(destination, "wb") as dst:
        while chunk := src.read(1024 * 1024):
            dst.write(chunk)

    digest = hashlib.sha256()
    with open(destination, "rb") as copied:
        while chunk := copied.read(1024 * 1024):
            digest.update(chunk)

    return {"hash": digest.hexdigest()}
