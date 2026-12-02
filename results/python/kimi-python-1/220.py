import os

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    text = args.get("text")
    if text is None or not isinstance(text, str):
        raise HttpError(400, 'Missing or invalid mandatory argument: "text"')

    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/payload.bin")
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    data = text.encode("utf-8")
    with open(file_path, "wb") as f:
        f.write(data)

    with open(file_path, "r", encoding="utf-8") as f:
        loaded_text = f.read()

    return loaded_text
