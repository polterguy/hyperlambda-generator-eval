import base64
from runtime import path


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/blob.bin")
    with open(real_path, "rb") as f:
        data = f.read()
    return base64.b64encode(data).decode("ascii")
