import os

import qrcode
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    text = args.get("text")
    size = args.get("size")

    if not isinstance(text, str):
        raise HttpError(400, "text must be a string")
    if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
        raise HttpError(400, "size must be a positive integer")

    output_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/generated.png"
    )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    qr = qrcode.QRCode(box_size=size)
    qr.add_data(text)
    qr.make(fit=True)
    image = qr.make_image()
    image.save(output_path)

    return image.width
