from PIL import Image
from runtime import HttpError, path


def handle(args, request, response):
    source = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png")
    destination = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.jpg")

    try:
        with Image.open(source) as image:
            width = image.width
            image.convert("RGB").save(destination, format="JPEG")
        exists = __import__("os").path.isfile(destination)
    except FileNotFoundError:
        raise HttpError(404, "Source PNG image not found")
    except Exception:
        raise HttpError(500, "Unable to convert PNG image")

    return {"exists": exists, "width": width}
