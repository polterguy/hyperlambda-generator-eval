import base64

from runtime import HttpError, path


def handle(args, request, response):
    try:
        with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/blob.bin"), "rb") as f:
            return base64.b64encode(f.read()).decode("ascii")
    except FileNotFoundError:
        raise HttpError(404, "File not found")
