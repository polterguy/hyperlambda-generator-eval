import math

import requests

from runtime import HttpError


_ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def _mandatory_string(args, key):
    if key not in args:
        raise HttpError(400, f"Missing mandatory argument: {key}")
    value = args[key]
    if not isinstance(value, str):
        raise HttpError(400, f"Argument {key} must be a string")
    return value


def _mandatory_decimal(args, key):
    if key not in args:
        raise HttpError(400, f"Missing mandatory argument: {key}")
    value = args[key]
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise HttpError(400, f"Argument {key} must be a decimal number")
    if isinstance(value, float) and not math.isfinite(value):
        raise HttpError(400, f"Argument {key} must be a finite decimal number")
    return value


def handle(args, request, response):
    name = _mandatory_string(args, "name")
    price = _mandatory_decimal(args, "price")

    headers = {}
    authorization = request.headers.get("Authorization")
    if authorization is not None:
        headers["Authorization"] = authorization
    x_echo = request.headers.get("X-Echo")
    if x_echo is not None:
        headers["X-Echo"] = x_echo

    try:
        endpoint_response = requests.put(
            _ECHO_URL,
            json={"name": name, "price": price},
            headers=headers,
            timeout=10,
        )
    except requests.RequestException as exc:
        raise HttpError(502, "Failed to call echo endpoint") from exc

    if not 200 <= endpoint_response.status_code < 300:
        raise HttpError(502, f"Echo endpoint returned HTTP {endpoint_response.status_code}")

    try:
        data = endpoint_response.json()
    except ValueError as exc:
        raise HttpError(502, "Echo endpoint did not return JSON") from exc

    body = data.get("body") if isinstance(data, dict) else None
    if not isinstance(body, dict) or "name" not in body or "price" not in body:
        raise HttpError(502, "Echo endpoint response did not include name and price under body")

    return {"name": body["name"], "price": body["price"]}
