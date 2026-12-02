import csv
import io
from email import policy
from email.parser import BytesParser

from runtime import HttpError, path


def handle(args, request, response):
    message_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml"
    )

    try:
        with open(message_path, "rb") as message_file:
            message = BytesParser(policy=policy.default).parse(message_file)
    except FileNotFoundError:
        raise HttpError(404, "Email message file not found")

    for part in message.walk():
        if part.get_content_type().lower() == "text/csv":
            content = part.get_content()
            if isinstance(content, bytes):
                content = content.decode(part.get_content_charset() or "utf-8")
            return list(csv.DictReader(io.StringIO(content)))

    raise HttpError(400, "Email message does not contain a text/csv part")
