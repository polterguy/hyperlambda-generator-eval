import os

from runtime import HttpError, path

PAYLOAD_VIRTUAL_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/io/payload.bin"


def handle(args, request, response):
    if "text" not in args:
        raise HttpError(400, 'Missing mandatory argument "text".')

    text = args["text"]
    if not isinstance(text, str):
        raise HttpError(400, 'Argument "text" must be a string.')

    file_path = path(PAYLOAD_VIRTUAL_PATH)
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    data = text.encode("utf-8")
    with open(file_path, "wb") as f:
        f.write(data)

    with open(file_path, "rb") as f:
        loaded_text = f.read().decode("utf-8")

    return loaded_text
