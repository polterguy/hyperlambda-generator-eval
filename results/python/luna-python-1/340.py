from PIL import Image
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    width = args.get("width")
    height = args.get("height")

    if isinstance(width, bool) or not isinstance(width, int) or width <= 0:
        raise HttpError(400, "width must be a positive integer")
    if isinstance(height, bool) or not isinstance(height, int) or height <= 0:
        raise HttpError(400, "height must be a positive integer")

    source = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png"
    )
    destination = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/thumb.png"
    )

    with Image.open(source) as image:
        image.resize((width, height)).save(destination)

    with Image.open(destination) as saved_image:
        saved_width, saved_height = saved_image.size

    return {"width": saved_width, "height": saved_height}
