from runtime import HttpError
import requests


def handle(args, request, response):
    token = args.get("token")
    name = args.get("name")

    if not isinstance(token, str) or not isinstance(name, str):
        raise HttpError(400, "token and name must be strings")

    url = "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo"

    try:
        result = requests.put(
            url,
            json={"name": name},
            headers={"Authorization": f"Bearer {token}"},
            timeout=30,
        )
        result.raise_for_status()
        echoed = result.json()
    except requests.RequestException:
        raise HttpError(502, "Echo endpoint request failed")
    except ValueError:
        raise HttpError(502, "Echo endpoint returned invalid JSON")

    return {"authorization": echoed.get("authorization")}
