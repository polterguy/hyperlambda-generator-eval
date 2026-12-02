from PIL import Image
from runtime import HttpError, path


def handle(args, request, response):
    cuts = {}
    for name in ("left", "top", "right", "bottom"):
        value = args.get(name)
        if isinstance(value, bool) or not isinstance(value, int):
            raise HttpError(400, f"{name} must be an integer")
        if value < 0:
            raise HttpError(400, f"{name} must be nonnegative")
        cuts[name] = value

    source = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png"
    )
    destination = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/cropped.png"
    )

    with Image.open(source) as image:
        width, height = image.size
        box = (
            cuts["left"],
            cuts["top"],
            width - cuts["right"],
            height - cuts["bottom"],
        )
        if box[0] >= box[2] or box[1] >= box[3]:
            raise HttpError(400, "Cuts must leave a nonempty image")

        cropped = image.crop(box)
        cropped.save(destination, format="PNG")
        result_width, result_height = cropped.size

    return {"width": result_width, "height": result_height}
