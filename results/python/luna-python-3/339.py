from PIL import Image
from runtime import HttpError, path


def handle(args, request, response):
    image_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png")
    try:
        with Image.open(image_path) as image:
            width, height = image.size
    except FileNotFoundError:
        raise HttpError(404, "Image file not found")
    except Exception:
        raise HttpError(500, "Could not read image file")
    return {"width": width, "height": height}
