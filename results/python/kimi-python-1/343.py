import os

import qrcode

from runtime import HttpError, path, virtual, db_path, log

OUTPUT_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/generated.png"


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str) or text == "":
        raise HttpError(400, "Mandatory argument 'text' is missing or is not a non-empty string.")

    size = args.get("size")
    if not isinstance(size, int) or isinstance(size, bool) or size < 1:
        raise HttpError(400, "Mandatory argument 'size' is missing or is not a positive integer.")

    qr = qrcode.QRCode(box_size=size)
    qr.add_data(text)
    qr.make(fit=True)
    img = qr.make_image().get_image()

    real_path = path(OUTPUT_PATH)
    os.makedirs(os.path.dirname(real_path), exist_ok=True)
    img.save(real_path)

    return img.size[0]
