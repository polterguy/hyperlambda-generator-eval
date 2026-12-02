from PIL import Image
from runtime import HttpError, path


def handle(args, request, response):
    edges = {}
    for name in ("left", "top", "right", "bottom"):
        value = args.get(name)
        if type(value) is not int or value < 0:
            raise HttpError(400, f"{name} must be a non-negative integer")
        edges[name] = value

    directory = "/modules/fine-tune-hyperlambda/generator-eval/workdir"
    with Image.open(path(f"{directory}/qr.png")) as image:
        x1 = image.width - edges["right"]
        y1 = image.height - edges["bottom"]
        if x1 <= edges["left"] or y1 <= edges["top"]:
            raise HttpError(400, "The crop must leave at least one pixel in each dimension")

        with image.crop((edges["left"], edges["top"], x1, y1)) as cropped:
            cropped.save(path(f"{directory}/cropped.png"))
            return {"width": cropped.width, "height": cropped.height}
