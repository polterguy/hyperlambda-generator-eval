import os

import qrcode
from runtime import HttpError, path


def handle(args, request, response):
    text = args.get("text")
    size = args.get("size")

    if not isinstance(text, str):
        raise HttpError(400, "Argument 'text' must be a string.")
    if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
        raise HttpError(400, "Argument 'size' must be a positive integer.")

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/generated.png"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    image = qrcode.make(text, box_size=size)
    image.save(output_path)
    return image.width
