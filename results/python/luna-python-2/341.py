from PIL import Image
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    cuts = {}
    for name in ("left", "top", "right", "bottom"):
        value = args.get(name)
        if isinstance(value, bool) or not isinstance(value, int):
            raise HttpError(400, f"'{name}' must be an integer")
        if value < 0:
            raise HttpError(400, f"'{name}' must be non-negative")
        cuts[name] = value

    source = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png"
    )
    destination = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/cropped.png"
    )

    with Image.open(source) as image:
        width, height = image.size
        new_width = width - cuts["left"] - cuts["right"]
        new_height = height - cuts["top"] - cuts["bottom"]
        if new_width <= 0 or new_height <= 0:
            raise HttpError(400, "The requested cuts leave no image area")

        cropped = image.crop(
            (
                cuts["left"],
                cuts["top"],
                width - cuts["right"],
                height - cuts["bottom"],
            )
        )
        cropped.save(destination)

    return {"width": new_width, "height": new_height}
