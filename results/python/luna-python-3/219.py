import base64

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/blob.bin"), "rb") as file:
        return base64.b64encode(file.read()).decode("ascii")
