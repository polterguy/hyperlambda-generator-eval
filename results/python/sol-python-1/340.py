from PIL import Image
from runtime import HttpError, path

WORKDIR = "/modules/fine-tune-hyperlambda/generator-eval/workdir"


def handle(args, request, response):
    width = args.get("width")
    height = args.get("height")
    for name, value in (("width", width), ("height", height)):
        if type(value) is not int or value <= 0:
            raise HttpError(400, f"{name} must be a positive integer")

    output = path(f"{WORKDIR}/thumb.png")
    with Image.open(path(f"{WORKDIR}/qr.png")) as source:
        with source.resize((width, height), Image.Resampling.NEAREST) as resized:
            resized.save(output, format="PNG")
            saved_width, saved_height = resized.size

    return {"width": saved_width, "height": saved_height}
