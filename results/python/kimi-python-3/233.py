import requests
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    token = args.get("token")
    name = args.get("name")

    if not isinstance(token, str) or not token:
        raise HttpError(400, "Missing or invalid mandatory argument 'token'")
    if not isinstance(name, str) or not name:
        raise HttpError(400, "Missing or invalid mandatory argument 'name'")

    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"

    try:
        resp = requests.put(
            url,
            json={"name": name},
            headers={"Authorization": f"Bearer {token}"},
            timeout=30,
        )
    except requests.RequestException as exc:
        log("error", "Echo endpoint request failed", error=str(exc))
        raise HttpError(502, "Failed to reach the echo endpoint")

    if resp.status_code >= 400:
        log("error", "Echo endpoint returned an error", status=resp.status_code)
        raise HttpError(502, f"Echo endpoint returned HTTP status {resp.status_code}")

    try:
        data = resp.json()
    except ValueError:
        raise HttpError(502, "Echo endpoint did not return valid JSON")

    if not isinstance(data, dict) or "authorization" not in data:
        raise HttpError(502, "Echo endpoint response is missing 'authorization'")

    return {"authorization": data["authorization"]}
