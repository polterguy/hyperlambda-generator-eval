from PIL import Image

from runtime import HttpError, path


def handle(args, request, response):
    for name in ("width", "height"):
        value = args.get(name)
        if type(value) is not int or value <= 0:
            raise HttpError(400, f"{name} must be a positive integer")

    directory = "/modules/fine-tune-hyperlambda/generator-eval/workdir"
    with Image.open(path(f"{directory}/qr.png")) as source:
        with source.resize(
            (args["width"], args["height"]), Image.Resampling.NEAREST
        ) as thumbnail:
            thumbnail.save(path(f"{directory}/thumb.png"), format="PNG")
            width, height = thumbnail.size

    return {"width": width, "height": height}
