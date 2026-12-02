import hashlib

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    source = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/customers.csv")
    destination = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/customers-copy.csv")

    # Copy the source file to the destination as a stream.
    try:
        with open(source, "rb") as src, open(destination, "wb") as dst:
            while True:
                chunk = src.read(65536)
                if not chunk:
                    break
                dst.write(chunk)
    except OSError as exc:
        raise HttpError(400, f"Unable to copy file: {exc}")

    # Load the copy and compute the SHA-256 hash of its content.
    try:
        sha256 = hashlib.sha256()
        with open(destination, "rb") as f:
            while True:
                chunk = f.read(65536)
                if not chunk:
                    break
                sha256.update(chunk)
    except OSError as exc:
        raise HttpError(400, f"Unable to read copied file: {exc}")

    return {"hash": sha256.hexdigest()}
