from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from runtime import path


def handle(args, request, response):
    entity = MIMEMultipart("mixed")
    entity.attach(MIMEText("Monthly staff export attached.", "plain"))

    attachment = MIMEBase("application", "octet-stream")
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"), "rb") as f:
        attachment.set_payload(f.read())
    encoders.encode_base64(attachment)
    attachment.add_header("Content-Disposition", "attachment", filename="staff.csv")
    entity.attach(attachment)

    entity.as_string()  # Generate the multipart boundary.
    return {"type": entity["Content-Type"]}
