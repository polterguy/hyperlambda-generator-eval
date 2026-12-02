from email.message import EmailMessage

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/staff.csv")
    try:
        with open(file_path, "rb") as f:
            attachment = f.read()
    except OSError:
        raise HttpError(404, "Attachment file not found")

    message = EmailMessage()
    message.set_content("Monthly staff export attached.")
    message.add_attachment(
        attachment,
        maintype="text",
        subtype="csv",
        filename="staff.csv",
    )
    return message["Content-Type"]
