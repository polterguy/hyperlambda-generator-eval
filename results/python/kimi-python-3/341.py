from runtime import HttpError, path, log
from PIL import Image

SOURCE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png"
TARGET = "/modules/fine-tune-hyperlambda/generator-eval/workdir/cropped.png"


def _mandatory_int(args, name):
    if name not in args:
        raise HttpError(400, f"Missing mandatory argument: {name}")
    value = args[name]
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, f"Argument '{name}' must be an int")
    if value < 0:
        raise HttpError(400, f"Argument '{name}' must not be negative")
    return value


def handle(args, request, response):
    left = _mandatory_int(args, "left")
    top = _mandatory_int(args, "top")
    right = _mandatory_int(args, "right")
    bottom = _mandatory_int(args, "bottom")

    src = path(SOURCE)
    dst = path(TARGET)

    try:
        img = Image.open(src)
    except FileNotFoundError:
        raise HttpError(400, f"Image not found: {SOURCE}")

    with img:
        img.load()
        width, height = img.size
        if left + right >= width or top + bottom >= height:
            raise HttpError(
                400,
                "Crop amounts are too large for the image "
                f"({width}x{height})",
            )
        cropped = img.crop((left, top, width - right, height - bottom))
        cropped.save(dst)
        new_width, new_height = cropped.size

    log(
        "info",
        "Image cropped",
        source=SOURCE,
        target=TARGET,
        left=left,
        top=top,
        right=right,
        bottom=bottom,
        width=new_width,
        height=new_height,
    )

    return {"width": new_width, "height": new_height}
