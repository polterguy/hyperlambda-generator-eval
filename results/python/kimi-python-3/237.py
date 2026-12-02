from runtime import HttpError, path, virtual, db_path, log
import requests

ECHO_URL = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"


def handle(args, request, response):
    name = args.get("name")
    city = args.get("city")

    if not isinstance(name, str):
        raise HttpError(400, "Missing or invalid mandatory argument 'name' (must be a string)")
    if not isinstance(city, str):
        raise HttpError(400, "Missing or invalid mandatory argument 'city' (must be a string)")

    try:
        resp = requests.post(
            ECHO_URL,
            data={"name": name, "city": city},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=30,
        )
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Echo endpoint request failed", error=str(exc))
        raise HttpError(502, f"Echo endpoint request failed: {exc}")

    try:
        payload = resp.json()
    except ValueError as exc:
        log("error", "Echo endpoint returned invalid JSON", error=str(exc))
        raise HttpError(502, "Echo endpoint returned invalid JSON")

    body = payload.get("body")
    if not isinstance(body, dict):
        log("error", "Echo endpoint response missing 'body' object")
        raise HttpError(502, "Echo endpoint response missing 'body' object")

    return {
        "name": body.get("name"),
        "city": body.get("city"),
    }
