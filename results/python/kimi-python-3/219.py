import base64

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/blob.bin")
    try:
        with open(real_path, "rb") as f:
            data = f.read()
    except OSError as exc:
        raise HttpError(404, f"File not found: {exc}")
    return base64.b64encode(data).decode("ascii")
