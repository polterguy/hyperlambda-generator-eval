from runtime import HttpError, path, virtual, db_path, log
from PIL import Image

SRC = "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png"
DST = "/modules/fine-tune-hyperlambda/generator-eval/workdir/thumb.png"


def handle(args, request, response):
    width = args.get("width")
    height = args.get("height")

    if isinstance(width, bool) or not isinstance(width, int):
        raise HttpError(400, "mandatory argument 'width' is missing or not an int")
    if isinstance(height, bool) or not isinstance(height, int):
        raise HttpError(400, "mandatory argument 'height' is missing or not an int")
    if width <= 0 or height <= 0:
        raise HttpError(400, "'width' and 'height' must be positive integers")

    with Image.open(path(SRC)) as img:
        resized = img.resize((width, height))
        resized.save(path(DST))

    with Image.open(path(DST)) as saved:
        saved_width, saved_height = saved.size

    return {"width": saved_width, "height": saved_height}
