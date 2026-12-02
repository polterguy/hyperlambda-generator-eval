from PIL import Image
from runtime import HttpError, path


def handle(args, request, response):
    values = {}
    for name in ("left", "top", "right", "bottom"):
        value = args.get(name)
        if not isinstance(value, int) or isinstance(value, bool):
            raise HttpError(400, f"{name} must be an int")
        if value < 0:
            raise HttpError(400, f"{name} must be non-negative")
        values[name] = value

    source = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png"
    )
    destination = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/cropped.png"
    )

    with Image.open(source) as image:
        width, height = image.size
        cropped_width = width - values["left"] - values["right"]
        cropped_height = height - values["top"] - values["bottom"]
        if cropped_width <= 0 or cropped_height <= 0:
            raise HttpError(400, "The requested crop must leave a non-empty image")

        cropped = image.crop(
            (
                values["left"],
                values["top"],
                width - values["right"],
                height - values["bottom"],
            )
        )
        cropped.save(destination, format="PNG")

    return {"width": cropped_width, "height": cropped_height}
