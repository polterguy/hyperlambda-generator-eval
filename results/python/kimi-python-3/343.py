import os

import qrcode

from runtime import HttpError, path


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str) or text == "":
        raise HttpError(400, 'Missing or invalid mandatory argument "text" (must be a non-empty string).')

    size = args.get("size")
    if isinstance(size, bool) or not isinstance(size, int) or size < 1:
        raise HttpError(400, 'Missing or invalid mandatory argument "size" (must be a positive integer).')

    qr = qrcode.QRCode(box_size=size)
    qr.add_data(text)
    qr.make(fit=True)
    image = qr.make_image().get_image()

    target = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/generated.png")
    os.makedirs(os.path.dirname(target), exist_ok=True)
    image.save(target)

    return image.size[0]
