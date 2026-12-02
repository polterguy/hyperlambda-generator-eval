import base64

from runtime import HttpError, path


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/blob.bin")
    try:
        with open(real_path, "rb") as f:
            data = f.read()
    except FileNotFoundError:
        raise HttpError(404, "File not found")
    except OSError:
        raise HttpError(500, "Could not read file")

    return base64.b64encode(data).decode("ascii")
