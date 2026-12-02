import csv
import io
from email import policy
from email.parser import BytesParser

from runtime import HttpError, path


def handle(args, request, response):
    with open(path("/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml"), "rb") as source:
        message = BytesParser(policy=policy.default).parse(source)

    for part in message.walk():
        if part.get_content_type() != "text/csv":
            continue

        payload = part.get_payload(decode=True)
        if payload is None:
            raise HttpError(422, "The text/csv part has no decodable content.")

        try:
            text = payload.decode(part.get_content_charset() or "utf-8")
            with io.StringIO(text.removeprefix("\ufeff"), newline="") as source:
                return list(csv.DictReader(source))
        except (LookupError, UnicodeError, csv.Error) as exc:
            raise HttpError(422, "The text/csv part could not be read.") from exc

    raise HttpError(404, "No text/csv part was found in the message.")
