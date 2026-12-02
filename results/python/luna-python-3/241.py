import requests
from runtime import HttpError


def handle(args, request, response):
    payload = {}
    for field in ("name", "email", "phone"):
        if field in args:
            if not isinstance(args[field], str):
                raise HttpError(400, f"{field} must be a string")
            payload[field] = args[field]

    try:
        result = requests.put(
            "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
            json=payload,
            timeout=30,
        )
        result.raise_for_status()
        echoed = result.json()
        body = echoed["body"]
        return {"count": len(body), "email": body.get("email")}
    except requests.RequestException as exc:
        raise HttpError(502, "Echo endpoint request failed") from exc
    except (ValueError, KeyError, TypeError) as exc:
        raise HttpError(502, "Echo endpoint returned an invalid response") from exc
