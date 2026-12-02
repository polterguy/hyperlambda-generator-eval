import os

from PIL import Image

from runtime import HttpError, path, virtual, db_path, log

IMAGE_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png"


def handle(args, request, response):
    real_path = path(IMAGE_PATH)

    if not os.path.isfile(real_path):
        raise HttpError(404, "Image file not found: {}".format(IMAGE_PATH))

    try:
        with Image.open(real_path) as img:
            width, height = img.size
    except Exception as exc:
        log("error", "Failed to read image dimensions", path=IMAGE_PATH, error=str(exc))
        raise HttpError(422, "Could not read image dimensions: {}".format(exc))

    log("info", "Image dimensions read", path=IMAGE_PATH, width=width, height=height)

    return {"width": width, "height": height}
