from PIL import Image
from runtime import HttpError, path

WORKDIR = "/modules/fine-tune-hyperlambda/generator-eval/workdir"


def handle(args, request, response):
    for name in ("left", "top", "right", "bottom"):
        value = args.get(name)
        if type(value) is not int or value < 0:
            raise HttpError(400, f"{name} must be a non-negative integer.")

    with Image.open(path(f"{WORKDIR}/qr.png")) as image:
        left, top = args["left"], args["top"]
        right = image.width - args["right"]
        bottom = image.height - args["bottom"]
        if left >= right or top >= bottom:
            raise HttpError(400, "The crop must leave at least one pixel in each dimension.")

        with image.crop((left, top, right, bottom)) as cropped:
            cropped.save(path(f"{WORKDIR}/cropped.png"), format="PNG")
            return {"width": cropped.width, "height": cropped.height}
