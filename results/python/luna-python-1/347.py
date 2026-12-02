import os
from email import policy
from email.message import EmailMessage
from email.parser import BytesParser

from runtime import HttpError, path


def handle(args, request, response):
    text = args.get("text")
    if not isinstance(text, str):
        raise HttpError(400, '"text" is required and must be a string')

    csv_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"
    )
    eml_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/outgoing.eml"
    )

    message = EmailMessage()
    message.set_content(text, subtype="plain", charset="utf-8")

    with open(csv_path, "rb") as file:
        message.add_attachment(
            file.read(),
            maintype="text",
            subtype="csv",
            filename="staff.csv",
        )

    os.makedirs(os.path.dirname(eml_path), exist_ok=True)
    with open(eml_path, "wb") as file:
        file.write(message.as_bytes(policy=policy.SMTP))

    with open(eml_path, "rb") as file:
        parsed = BytesParser(policy=policy.default).parse(file)

    plain_part = next(
        part for part in parsed.walk() if part.get_content_type() == "text/plain"
    )
    content = plain_part.get_content()
    if content == text + "\n":
        content = text

    return {
        "parts": len(parsed.get_payload()),
        "text": content,
    }
