from pathlib import Path

import qrcode
from qrcode.exceptions import DataOverflowError
from runtime import HttpError, path


def handle(args, request, response):
    text = args.get("text")
    size = args.get("size")

    if not isinstance(text, str):
        raise HttpError(400, "text must be a string")
    if type(size) is not int or size <= 0:
        raise HttpError(400, "size must be a positive integer")

    qr = qrcode.QRCode(box_size=size)
    try:
        qr.add_data(text)
        qr.make(fit=True)
    except UnicodeEncodeError:
        raise HttpError(400, "text must be valid UTF-8") from None
    except DataOverflowError:
        raise HttpError(400, "text is too long for a QR code") from None

    image = qr.make_image()
    output = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/generated.png"))
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, format="PNG")
    return image.get_image().width
