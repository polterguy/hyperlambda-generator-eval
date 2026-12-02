import os
from email import policy
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.parser import BytesParser
from email import encoders

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if "text" not in args or not isinstance(args["text"], str):
        raise HttpError(400, '"text" is required and must be a string')

    workdir = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir"
    )
    source_path = os.path.join(workdir, "staff.csv")
    output_path = os.path.join(workdir, "outgoing.eml")

    with open(source_path, "rb") as f:
        csv_data = f.read()

    message = MIMEMultipart("mixed")
    message.attach(MIMEText(args["text"], "plain", "utf-8"))

    attachment = MIMEBase("text", "csv")
    attachment.set_payload(csv_data)
    encoders.encode_base64(attachment)
    attachment.add_header("Content-Disposition", "attachment", filename="staff.csv")
    message.attach(attachment)

    with open(output_path, "wb") as f:
        f.write(message.as_bytes(policy=policy.SMTP))

    with open(output_path, "rb") as f:
        parsed = BytesParser(policy=policy.default).parse(f)

    text_part = next(
        part for part in parsed.walk()
        if part.get_content_type() == "text/plain"
    )

    return {
        "parts": len(parsed.get_payload()),
        "text": text_part.get_content(),
    }
