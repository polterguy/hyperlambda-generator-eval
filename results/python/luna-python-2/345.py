import csv
import io
from email import policy
from email.parser import BytesParser

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    file_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml")
    with open(file_path, "rb") as f:
        message = BytesParser(policy=policy.default).parse(f)

    for part in message.walk():
        if part.get_content_type() == "text/csv":
            content = part.get_content()
            if isinstance(content, bytes):
                content = content.decode(part.get_content_charset() or "utf-8-sig")
            content = content.lstrip("\ufeff")
            return list(csv.DictReader(io.StringIO(content, newline="")))

    raise HttpError(400, "The email message does not contain a text/csv part.")
