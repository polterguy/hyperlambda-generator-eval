from pathlib import Path

from runtime import HttpError, path


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, "text is required and must be a string")

    try:
        data = text.encode("utf-8")
    except UnicodeEncodeError:
        raise HttpError(400, "text must be valid Unicode") from None

    payload = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/io/payload.bin"))
    payload.parent.mkdir(parents=True, exist_ok=True)
    payload.write_bytes(data)
    return payload.read_bytes().decode("utf-8")
