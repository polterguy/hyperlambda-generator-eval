import csv
import io
from email import policy
from email.parser import BytesParser

from runtime import HttpError, path


def handle(args, request, response):
    filename = "/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml"
    with open(path(filename), "rb") as source:
        message = BytesParser(policy=policy.default).parse(source)

    for part in message.walk():
        if part.get_content_type() == "text/csv" and not part.is_multipart():
            payload = part.get_payload(decode=True)
            charset = part.get_content_charset() or "utf-8"
            text = payload.decode(charset).removeprefix("\ufeff")
            with io.StringIO(text, newline="") as source:
                return list(csv.DictReader(source))

    raise HttpError(422, "The message contains no text/csv part.")
