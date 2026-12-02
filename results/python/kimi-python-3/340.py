from runtime import HttpError, path

from PIL import Image

SOURCE = "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png"
DESTINATION = "/modules/fine-tune-hyperlambda/generator-eval/workdir/thumb.png"


def _mandatory_int(args, name):
    value = args.get(name)
    if isinstance(value, bool) or not isinstance(value, int):
        raise HttpError(400, f"argument '{name}' is mandatory and must be an int")
    if value <= 0:
        raise HttpError(400, f"argument '{name}' must be a positive integer")
    return value


def handle(args, request, response):
    width = _mandatory_int(args, "width")
    height = _mandatory_int(args, "height")

    with Image.open(path(SOURCE)) as image:
        resized = image.resize((width, height))
        resized.save(path(DESTINATION))

    with Image.open(path(DESTINATION)) as saved:
        saved_width, saved_height = saved.size

    return {"width": saved_width, "height": saved_height}
