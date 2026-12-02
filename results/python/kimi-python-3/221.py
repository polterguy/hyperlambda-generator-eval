import hashlib

from runtime import HttpError, path


SRC = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/customers.csv"
DST = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/customers-copy.csv"


def handle(args, request, response):
    # Open the source as a stream and save that stream to the destination.
    try:
        with open(path(SRC), "rb") as in_stream, open(path(DST), "wb") as out_stream:
            while True:
                chunk = in_stream.read(65536)
                if not chunk:
                    break
                out_stream.write(chunk)
    except FileNotFoundError:
        raise HttpError(404, f"file not found: {SRC}")
    except OSError as exc:
        raise HttpError(500, f"I/O error: {exc}")

    # Load the copy and compute the SHA-256 hash of its content.
    try:
        with open(path(DST), "rb") as copy_stream:
            digest = hashlib.sha256(copy_stream.read()).hexdigest()
    except OSError as exc:
        raise HttpError(500, f"I/O error: {exc}")

    return {"hash": digest}
