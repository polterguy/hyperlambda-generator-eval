import re

import requests
from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/"
    "fine-tune-hyperlambda/generator-eval/fixtures/echo"
)


def handle(args, request, response):
    value = args.get("id")
    if type(value) is str and re.fullmatch(r"[+-]?[0-9]+", value):
        try:
            value = int(value)
        except ValueError:
            raise HttpError(400, "id must be a signed 64-bit integer") from None

    if type(value) is not int or not -(2**63) <= value < 2**63:
        raise HttpError(400, "id must be a signed 64-bit integer")

    try:
        with requests.Session() as session:
            session.trust_env = False
            reply = session.delete(
                ECHO_URL, params={"id": value}, timeout=10, allow_redirects=False
            )
            if not 200 <= reply.status_code < 300:
                raise HttpError(502, "The echo endpoint returned an unsuccessful status")
            echoed = reply.json()
            return {"verb": echoed["verb"], "id": echoed["body"]["id"]}
    except (requests.RequestException, ValueError, KeyError, TypeError):
        raise HttpError(502, "Could not read the echo endpoint response") from None
