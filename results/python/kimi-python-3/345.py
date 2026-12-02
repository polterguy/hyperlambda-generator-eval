import csv
import email
import email.policy
import io

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    real_path = path("/modules/fine-tune-hyperlambda/generator-eval/workdir/message.eml")

    with open(real_path, "rb") as f:
        message = email.message_from_binary_file(f, policy=email.policy.default)

    csv_part = None
    for part in message.walk():
        if part.get_content_type() == "text/csv":
            csv_part = part
            break

    if csv_part is None:
        raise HttpError(422, "The message contains no part with content type text/csv")

    content = csv_part.get_content()
    if isinstance(content, bytes):
        charset = csv_part.get_content_charset() or "utf-8"
        content = content.decode(charset, errors="replace")

    reader = csv.DictReader(io.StringIO(content))
    return [dict(row) for row in reader]
