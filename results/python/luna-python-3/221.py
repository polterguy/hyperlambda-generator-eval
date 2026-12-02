import hashlib
import shutil

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    source = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/customers.csv")
    destination = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/customers-copy.csv")

    try:
        with open(source, "rb") as src, open(destination, "wb") as dst:
            shutil.copyfileobj(src, dst)

        digest = hashlib.sha256()
        with open(destination, "rb") as copied:
            for chunk in iter(lambda: copied.read(1024 * 1024), b""):
                digest.update(chunk)

        return {"hash": digest.hexdigest()}
    except OSError as exc:
        raise HttpError(500, "Unable to copy or hash the customer file") from exc
