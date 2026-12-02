import base64
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser
from pathlib import Path

from runtime import HttpError, path


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, '"text" is required and must be a string')

    attachment_path = Path(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")
    )
    outgoing_path = Path(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/outgoing.eml")
    )

    message = EmailMessage()
    message.make_mixed()

    text_part = EmailMessage()
    text_part.set_type("text/plain")
    text_part.set_param("charset", "utf-8")
    text_part["Content-Transfer-Encoding"] = "base64"
    text_part.set_payload(
        base64.encodebytes(text.encode("utf-8")).decode("ascii")
    )
    message.attach(text_part)

    message.add_attachment(
        attachment_path.read_bytes(),
        maintype="text",
        subtype="csv",
        filename=attachment_path.name,
    )

    outgoing_path.parent.mkdir(parents=True, exist_ok=True)
    outgoing_path.write_bytes(message.as_bytes(policy=policy.SMTP))

    parsed = BytesParser(policy=policy.default).parsebytes(outgoing_path.read_bytes())
    parts = [part for part in parsed.walk() if not part.is_multipart()]
    plain_part = next(
        (part for part in parts if part.get_content_type() == "text/plain"),
        None,
    )

    return {
        "parts": len(parts),
        "text": plain_part.get_content() if plain_part is not None else None,
    }
