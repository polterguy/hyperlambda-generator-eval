import requests

from runtime import HttpError

ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def handle(args, request, response):
    name = args.get("name")
    if not isinstance(name, str):
        raise HttpError(400, "Missing or invalid mandatory argument: name (must be a string)")

    price = args.get("price")
    if isinstance(price, bool) or not isinstance(price, (int, float)):
        raise HttpError(400, "Missing or invalid mandatory argument: price (must be a decimal)")

    try:
        res = requests.put(ECHO_URL, json={"name": name, "price": price}, timeout=30)
    except requests.RequestException as exc:
        raise HttpError(502, f"Echo endpoint unreachable: {exc}")

    try:
        echoed = res.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return valid JSON")

    body = echoed.get("body")
    if not isinstance(body, dict) or "name" not in body or "price" not in body:
        raise HttpError(502, "Echo endpoint response is missing the echoed arguments under 'body'")

    return {"name": body["name"], "price": body["price"]}
