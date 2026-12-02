from PIL import Image
from runtime import HttpError, path

WORKDIR = "/modules/fine-tune-hyperlambda/generator-eval/workdir"


def handle(args, request, response):
    margins = {}
    for name in ("left", "top", "right", "bottom"):
        value = args.get(name)
        if type(value) is not int or value < 0:
            raise HttpError(400, f"{name} must be a non-negative integer")
        margins[name] = value

    with Image.open(path(f"{WORKDIR}/qr.png")) as image:
        left = margins["left"]
        top = margins["top"]
        right = image.width - margins["right"]
        bottom = image.height - margins["bottom"]

        if left >= right or top >= bottom:
            raise HttpError(400, "The crop must leave a non-empty image")

        with image.crop((left, top, right, bottom)) as cropped:
            cropped.save(path(f"{WORKDIR}/cropped.png"), format="PNG")
            return {"width": cropped.width, "height": cropped.height}
