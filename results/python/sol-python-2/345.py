import csv
import io
from email import policy
from email.parser import BytesParser

from runtime import HttpError, path


def handle(args, request, response):
    with open(
        path("/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml"),
        "rb",
    ) as source:
        message = BytesParser(policy=policy.default).parse(source)

    for part in message.walk():
        if part.get_content_type() != "text/csv":
            continue

        try:
            text = part.get_content(errors="strict").removeprefix("\ufeff")
            with io.StringIO(text, newline="") as source:
                return list(csv.DictReader(source, strict=True))
        except (UnicodeError, LookupError, csv.Error) as exc:
            raise HttpError(422, "The text/csv part could not be read.") from exc

    raise HttpError(422, "The message does not contain a text/csv part.")
