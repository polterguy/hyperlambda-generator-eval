from PIL import Image
from runtime import HttpError, path


def handle(args, request, response):
    source = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png")
    destination = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.jpg")

    try:
        with Image.open(source) as image:
            width = image.width
            image.convert("RGB").save(destination, format="JPEG")
    except FileNotFoundError:
        raise HttpError(404, "Source PNG image not found")

    return {"exists": __import__("os").path.isfile(destination), "width": width}
