import os

from PIL import Image

from runtime import HttpError, path, virtual, db_path, log

SRC = "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png"
DST = "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.jpg"


def handle(args, request, response):
    src_real = path(SRC)
    dst_real = path(DST)

    if not os.path.isfile(src_real):
        raise HttpError(404, "Source PNG image not found")

    with Image.open(src_real) as img:
        if img.mode in ("RGBA", "LA", "P"):
            rgba = img.convert("RGBA")
            background = Image.new("RGB", rgba.size, (255, 255, 255))
            background.paste(rgba, mask=rgba.split()[-1])
            rgb = background
        else:
            rgb = img.convert("RGB")
        rgb.save(dst_real, "JPEG")

        width = rgb.width

    exists = os.path.isfile(dst_real)
    log("info", "Converted PNG to JPEG", src=SRC, dst=DST, exists=exists, width=width)

    return {"exists": exists, "width": width}
