from pathlib import Path

import qrcode
from qrcode.exceptions import DataOverflowError

from runtime import HttpError, path


def handle(args, request, response):
    text = args.get("text")
    size = args.get("size")

    if not isinstance(text, str):
        raise HttpError(400, "text must be a string")
    if type(size) is not int or size < 1:
        raise HttpError(400, "size must be a positive integer")

    code = qrcode.QRCode(box_size=size)
    try:
        code.add_data(text)
        code.make(fit=True)
    except UnicodeEncodeError:
        raise HttpError(400, "text must contain valid Unicode") from None
    except DataOverflowError:
        raise HttpError(400, "text is too long for a QR code") from None

    width = (code.modules_count + 2 * code.border) * size
    if width > 8192:
        raise HttpError(400, "size would produce an image wider than 8192 pixels")

    destination = Path(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/generated.png")
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    image = code.make_image()
    image.save(destination, format="PNG")
    return width
