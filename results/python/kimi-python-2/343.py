import os

import qrcode
from PIL import Image

from runtime import HttpError, path

OUTPUT_VIRTUAL_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/generated.png"


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "Mandatory argument 'text' is missing or is not a string.")

    size = args.get("size")
    if isinstance(size, bool) or not isinstance(size, int):
        raise HttpError(400, "Mandatory argument 'size' is missing or is not an int.")
    if size < 1:
        raise HttpError(400, "Argument 'size' must be a positive integer.")

    qr = qrcode.QRCode(box_size=size)
    qr.add_data(text)
    qr.make(fit=True)
    image = qr.make_image()

    real_path = path(OUTPUT_VIRTUAL_PATH)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    image.save(real_path)

    with Image.open(real_path) as saved:
        width = saved.width

    return width
