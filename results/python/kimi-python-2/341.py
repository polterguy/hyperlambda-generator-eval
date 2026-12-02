from runtime import HttpError, path, virtual, db_path, log

from PIL import Image

SOURCE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png"
TARGET = "/modules/fine-tune-hyperlambda/generator-eval/workdir/cropped.png"


def _mandatory_int(args, name):
    if name not in args:
        raise HttpError(400, f"Missing mandatory argument: {name}")
    value = args[name]
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, f"Argument {name} must be an int")
    if value < 0:
        raise HttpError(400, f"Argument {name} must not be negative")
    return value


def handle(args, request, response):
    left = _mandatory_int(args, "left")
    top = _mandatory_int(args, "top")
    right = _mandatory_int(args, "right")
    bottom = _mandatory_int(args, "bottom")

    try:
        with Image.open(path(SOURCE)) as img:
            img.load()
            if left + right >= img.width or top + bottom >= img.height:
                raise HttpError(
                    400,
                    "Crop amounts exceed the image dimensions "
                    f"({img.width}x{img.height})",
                )
            cropped = img.crop(
                (left, top, img.width - right, img.height - bottom)
            )
            cropped.save(path(TARGET), format="PNG")
            width, height = cropped.size
    except HttpError:
        raise
    except FileNotFoundError:
        raise HttpError(400, f"Image not found: {SOURCE}")

    log("info", "Image cropped", source=SOURCE, target=TARGET,
        left=left, top=top, right=right, bottom=bottom,
        width=width, height=height)

    return {"width": width, "height": height}
