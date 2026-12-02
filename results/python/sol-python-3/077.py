from email.message import EmailMessage
from email.policy import SMTP
from pathlib import Path

from runtime import path


def handle(args, request, response):
    attachment = Path(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"))

    message = EmailMessage(policy=SMTP)
    message.set_content("Monthly staff export attached.")
    message.add_attachment(
        attachment.read_bytes(),
        maintype="text",
        subtype="csv",
        filename="staff.csv",
    )

    # Serialization generates the multipart boundary.
    message.as_bytes()
    return {"type": str(message["Content-Type"])}
