from PIL import Image
from runtime import HttpError, path


def handle(args, request, response):
    width = args.get("width")
    height = args.get("height")
    for name, value in (("width", width), ("height", height)):
        if type(value) is not int or not 1 <= value <= 2**31 - 1:
            raise HttpError(400, f"{name} must be an integer between 1 and {2**31 - 1}")

    directory = "/modules/fine-tune-hyperlambda/generator-eval/workdir"
    with Image.open(path(f"{directory}/qr.png")) as source:
        with source.resize((width, height), Image.Resampling.NEAREST) as thumbnail:
            thumbnail.save(path(f"{directory}/thumb.png"), format="PNG")
            return {"width": thumbnail.width, "height": thumbnail.height}
