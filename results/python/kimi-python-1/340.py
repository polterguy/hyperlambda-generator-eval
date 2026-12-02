from runtime import HttpError, path, virtual, db_path, log
from PIL import Image

SRC = "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png"
DST = "/modules/fine-tune-hyperlambda/generator-eval/workdir/thumb.png"


def _parse_int(args, name):
    if name not in args or args[name] is None:
        raise HttpError(400, f"missing mandatory argument: {name}")
    value = args[name]
    if isinstance(value, bool):
        raise HttpError(400, f"argument {name} must be an integer")
    if isinstance(value, int):
        n = value
    elif isinstance(value, float) and value.is_integer():
        n = int(value)
    elif isinstance(value, str):
        try:
            n = int(value.strip())
        except ValueError:
            raise HttpError(400, f"argument {name} must be an integer")
    else:
        raise HttpError(400, f"argument {name} must be an integer")
    if n <= 0:
        raise HttpError(400, f"argument {name} must be a positive integer")
    return n


def handle(args, request, response):
    width = _parse_int(args, "width")
    height = _parse_int(args, "height")

    src_path = path(SRC)
    dst_path = path(DST)

    try:
        with Image.open(src_path) as im:
            im.load()
            resized = im.resize((width, height))
            resized.save(dst_path)
    except FileNotFoundError:
        raise HttpError(404, "source image not found")

    with Image.open(dst_path) as saved:
        w, h = saved.size

    log("info", "image resized", width=w, height=h, output=virtual(dst_path))
    return {"width": w, "height": h}
