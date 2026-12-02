import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    text = args.get("text")
    if text is None:
        raise HttpError(400, "Missing mandatory argument: text")
    if not isinstance(text, str):
        raise HttpError(400, "Argument 'text' must be a string")

    data = text.encode("utf-8")

    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/payload.bin")
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    with open(file_path, "wb") as f:
        f.write(data)

    with open(file_path, "r", encoding="utf-8") as f:
        loaded_text = f.read()

    return loaded_text
