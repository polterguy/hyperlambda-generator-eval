import requests
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"
    payload = {
        "user": {
            "name": "Ada",
            "roles": ["admin", "developer"],
        }
    }

    try:
        result = requests.post(url, json=payload, timeout=30)
        result.raise_for_status()
        echoed = result.json()
        return echoed["body"]["user"]["roles"][1]
    except requests.RequestException as exc:
        raise HttpError(502, f"Echo request failed: {exc}") from exc
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise HttpError(502, "Echo response did not contain the expected roles") from exc
