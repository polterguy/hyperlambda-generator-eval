from pathlib import Path

import qrcode
from qrcode.exceptions import DataOverflowError

from runtime import HttpError, path


def handle(args, request, response):
    text = args.get("text")
    size = args.get("size")

    if not isinstance(text, str):
        raise HttpError(400, "text must be a string.")
    if type(size) is not int or size < 1:
        raise HttpError(400, "size must be a positive integer.")

    qr = qrcode.QRCode(box_size=size)
    try:
        qr.add_data(text)
        qr.make(fit=True)
    except UnicodeEncodeError:
        raise HttpError(400, "text must contain valid Unicode.") from None
    except DataOverflowError:
        raise HttpError(400, "text is too long to fit in a QR code.") from None

    width = (qr.modules_count + 2 * qr.border) * size
    if width > 8192:
        raise HttpError(400, "The resulting QR code cannot exceed 8192 pixels per side.")

    destination = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/generated.png"))
    destination.parent.mkdir(parents=True, exist_ok=True)
    image = qr.make_image()
    image.save(destination)
    return width
