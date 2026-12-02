from runtime import HttpError, path, virtual, db_path, log
from PIL import Image

SOURCE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png"
DEST = "/modules/fine-tune-hyperlambda/generator-eval/workdir/cropped.png"


def _require_int(args, name):
    if name not in args:
        raise HttpError(400, f"Missing mandatory argument: {name}")
    value = args[name]
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, f"Argument '{name}' must be an int")
    if value < 0:
        raise HttpError(400, f"Argument '{name}' must be non-negative")
    return value


def handle(args, request, response):
    left = _require_int(args, "left")
    top = _require_int(args, "top")
    right = _require_int(args, "right")
    bottom = _require_int(args, "bottom")

    try:
        with Image.open(path(SOURCE)) as img:
            w, h = img.size
            new_w = w - left - right
            new_h = h - top - bottom
            if new_w < 1 or new_h < 1:
                raise HttpError(400, "Crop amounts exceed the image dimensions")
            cropped = img.crop((left, top, w - right, h - bottom))
            cropped.save(path(DEST))
    except HttpError:
        raise
    except FileNotFoundError:
        raise HttpError(404, "Source image not found")
    except Exception:
        raise HttpError(500, "Failed to process the image")

    log("info", "Image cropped", source=SOURCE, dest=DEST,
        left=left, top=top, right=right, bottom=bottom,
        width=new_w, height=new_h)

    return {"width": new_w, "height": new_h}
