from PIL import Image

from runtime import HttpError, path


def handle(args, request, response):
    image_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png")
    try:
        with Image.open(image_path) as img:
            width, height = img.size
    except FileNotFoundError:
        raise HttpError(404, "Image file not found")
    return {"width": width, "height": height}
