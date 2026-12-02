import requests

from runtime import HttpError

ECHO_URL = (
    "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
    "generator-eval/fixtures/echo"
)


def handle(args, request, response):
    name = args.get("name")
    city = args.get("city")

    if not isinstance(name, str) or not name:
        raise HttpError(400, "Missing or invalid mandatory argument 'name'")
    if not isinstance(city, str) or not city:
        raise HttpError(400, "Missing or invalid mandatory argument 'city'")

    try:
        echo_response = requests.post(
            ECHO_URL,
            data={"name": name, "city": city},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=30,
        )
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to reach echo endpoint: {exc}")

    if echo_response.status_code != 200:
        raise HttpError(
            502,
            f"Echo endpoint responded with status {echo_response.status_code}",
        )

    try:
        echoed = echo_response.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return valid JSON")

    body = echoed.get("body") or {}

    return {
        "name": body.get("name"),
        "city": body.get("city"),
    }
