from runtime import HttpError, path

from PIL import Image


def handle(args, request, response):
    try:
        with Image.open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png")) as image:
            return {"width": image.width, "height": image.height}
    except FileNotFoundError:
        raise HttpError(404, "Image file not found")
    except OSError:
        raise HttpError(400, "File is not a valid image")
