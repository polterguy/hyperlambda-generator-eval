import csv
from email import policy
from email.parser import BytesParser
from io import StringIO

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    message_path = path(
        "/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml"
    )

    with open(message_path, "rb") as message_file:
        message = BytesParser(policy=policy.default).parse(message_file)

    csv_part = next(
        (part for part in message.walk() if part.get_content_type() == "text/csv"),
        None,
    )
    if csv_part is None:
        raise HttpError(400, "The email message does not contain a text/csv part.")

    content = csv_part.get_content()
    if isinstance(content, bytes):
        content = content.decode(csv_part.get_content_charset() or "utf-8-sig")
    else:
        content = content.lstrip("\ufeff")

    return list(csv.DictReader(StringIO(content, newline="")))
