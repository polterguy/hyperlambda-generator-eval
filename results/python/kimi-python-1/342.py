import os

from PIL import Image

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    src = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png")
    dst = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.jpg")

    if not os.path.exists(src):
        raise HttpError(404, "Source PNG image not found")

    with Image.open(src) as img:
        width = img.width
        # JPEG does not support transparency or palette modes; convert to RGB.
        if img.mode != "RGB":
            img = img.convert("RGB")
        else:
            img = img.copy()
        img.save(dst, "JPEG")

    return {"exists": os.path.exists(dst), "width": width}
