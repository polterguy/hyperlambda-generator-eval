import base64

from runtime import path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/blob.bin"), "rb") as blob:
        return base64.b64encode(blob.read()).decode("ascii")
