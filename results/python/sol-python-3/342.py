from pathlib import Path

from PIL import Image
from runtime import path


def handle(args, request, response):
    directory = "/modules/fine-tune-hyperlambda/generator-eval/workdir"
    source = path(f"{directory}/qr.png")
    destination = Path(path(f"{directory}/qr.jpg"))

    with Image.open(source) as image:
        with image.convert("RGB") as jpeg:
            jpeg.save(destination, format="JPEG")
            width = jpeg.width

    return {"exists": destination.is_file(), "width": width}
