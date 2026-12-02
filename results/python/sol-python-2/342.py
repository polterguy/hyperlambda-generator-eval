from pathlib import Path

from PIL import Image
from runtime import path


def handle(args, request, response):
    source = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png")
    destination = Path(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.jpg")
    )

    with Image.open(source) as image:
        rgba = image.convert("RGBA")
        rgb = Image.new("RGB", rgba.size, "white")
        rgb.paste(rgba, mask=rgba.getchannel("A"))
        rgb.save(destination, format="JPEG", quality=95)
        width = rgb.width

    return {"exists": destination.is_file(), "width": width}
