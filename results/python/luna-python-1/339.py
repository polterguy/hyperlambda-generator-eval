from PIL import Image
from runtime import path


def handle(args, request, response):
    with Image.open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png")) as image:
        width, height = image.size
    return {"width": width, "height": height}
