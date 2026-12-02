from pathlib import Path

from runtime import HttpError, path


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "The 'text' argument is required and must be a string.")

    try:
        data = text.encode("utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, "The 'text' argument must contain valid Unicode.") from None

    destination = Path(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/payload.bin")
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)
    return destination.read_bytes().decode("utf-8")
