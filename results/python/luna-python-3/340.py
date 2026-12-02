from PIL import Image
from runtime import HttpError, path


def handle(args, request, response):
    dimensions = {}

    for name in ("width", "height"):
        value = args.get(name)
        if isinstance(value, bool) or not isinstance(value, int):
            raise HttpError(400, f"{name} must be an integer")
        if value <= 0:
            raise HttpError(400, f"{name} must be greater than zero")
        dimensions[name] = value

    source = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png"
    )
    destination = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/thumb.png"
    )

    with Image.open(source) as image:
        resized = image.resize((dimensions["width"], dimensions["height"]))
        resized.save(destination, format="PNG")

    with Image.open(destination) as saved:
        width, height = saved.size

    return {"width": width, "height": height}
