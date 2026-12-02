import os
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from runtime import HttpError, path

ATTACHMENT_PATH = "/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"
TEXT_CONTENT = "Monthly staff export attached."


def handle(args, request, response):
    real_path = path(ATTACHMENT_PATH)
    try:
        with open(real_path, "rb") as f:
            attachment_data = f.read()
    except OSError:
        raise HttpError(404, "attachment not found")

    message = MIMEMultipart("mixed")
    message.attach(MIMEText(TEXT_CONTENT, "plain", "utf-8"))

    attachment = MIMEBase("application", "octet-stream")
    attachment.set_payload(attachment_data)
    encoders.encode_base64(attachment)
    attachment.add_header(
        "Content-Disposition",
        "attachment",
        filename=os.path.basename(real_path),
    )
    message.attach(attachment)

    return {"type": message["Content-Type"]}
