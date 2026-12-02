import os

from PIL import Image

from runtime import path


def handle(args, request, response):
    src = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.png")
    dst = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/qr.jpg")

    img = Image.open(src)
    if img.mode in ("RGBA", "LA", "P"):
        img = img.convert("RGBA")
        background = Image.new("RGB", img.size, (255, 255, 255))
        background.paste(img, mask=img.split()[3])
        img = background
    elif img.mode != "RGB":
        img = img.convert("RGB")

    img.save(dst, "JPEG")

    width, _ = img.size
    return {"exists": os.path.exists(dst), "width": width}
