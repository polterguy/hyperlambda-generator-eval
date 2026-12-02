from PIL import Image
from runtime import HttpError, path


def handle(args, request, response):
    width = args.get("width")
    height = args.get("height")

    if isinstance(width, bool) or not isinstance(width, int):
        raise HttpError(400, "width must be an integer")
    if isinstance(height, bool) or not isinstance(height, int):
        raise HttpError(400, "height must be an integer")
    if width <= 0 or height <= 0:
        raise HttpError(400, "width and height must be positive")

    source = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png"
    )
    destination = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/thumb.png"
    )

    with Image.open(source) as image:
        image.resize((width, height)).save(destination)

    with Image.open(destination) as saved:
        return {"width": saved.width, "height": saved.height}
