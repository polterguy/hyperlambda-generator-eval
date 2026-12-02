from hashlib import sha256
from shutil import copyfileobj

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    source = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/customers.csv"
    )
    destination = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/customers-copy.csv"
    )

    try:
        with open(source, "rb") as source_stream, open(destination, "wb") as destination_stream:
            copyfileobj(source_stream, destination_stream)

        digest = sha256()
        with open(destination, "rb") as copied_stream:
            for chunk in iter(lambda: copied_stream.read(1024 * 1024), b""):
                digest.update(chunk)

        return {"hash": digest.hexdigest()}
    except OSError as exc:
        log("error", "Failed to copy or hash customers CSV", error=str(exc))
        raise HttpError(500, "Failed to copy or hash customers CSV") from exc
