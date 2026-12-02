from email.message import EmailMessage
from runtime import path


def handle(args, request, response):
    filename = "staff.csv"
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv"),
        "rb",
    ) as attachment:
        content = attachment.read()

    message = EmailMessage()
    message.set_content("Monthly staff export attached.")
    message.add_attachment(
        content, maintype="text", subtype="csv", filename=filename
    )
    message.as_bytes()  # Generate the multipart boundary.
    return {"type": str(message["Content-Type"])}
