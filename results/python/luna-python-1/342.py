import os

from PIL import Image
from runtime import path


def handle(args, request, response):
    source = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png")
    destination = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.jpg")

    with Image.open(source) as image:
        width = image.width
        if image.mode in ("RGBA", "LA") or "transparency" in image.info:
            rgba = image.convert("RGBA")
            background = Image.new("RGB", rgba.size, "white")
            background.paste(rgba, mask=rgba.getchannel("A"))
            background.save(destination, format="JPEG")
        else:
            image.convert("RGB").save(destination, format="JPEG")

    return {"exists": os.path.isfile(destination), "width": width}
