import os
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from runtime import path


def handle(args, request, response):
    msg = MIMEMultipart("mixed")

    text_part = MIMEText("Monthly staff export attached.", "plain")
    msg.attach(text_part)

    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")
    with open(real_path, "rb") as f:
        data = f.read()

    attachment = MIMEBase("application", "octet-stream")
    attachment.set_payload(data)
    encoders.encode_base64(attachment)
    attachment.add_header(
        "Content-Disposition", "attachment", filename=os.path.basename(real_path)
    )
    msg.attach(attachment)

    return {"type": msg["Content-Type"]}
