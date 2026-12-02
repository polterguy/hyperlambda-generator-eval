import requests

from runtime import HttpError


def handle(args, request, response):
    name = args.get("name")
    city = args.get("city")

    if not isinstance(name, str) or not isinstance(city, str):
        raise HttpError(400, '"name" and "city" must be strings')

    try:
        upstream = requests.post(
            "http://localhost:5000/magic/modules/fine-tune-hyperlambda/generator-eval/fixtures/echo",
            data={"name": name, "city": city},
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=10,
        )
        upstream.raise_for_status()
        body = upstream.json()["body"]
        return {"name": body["name"], "city": body["city"]}
    except requests.RequestException:
        raise HttpError(502, "Echo endpoint request failed")
    except (ValueError, KeyError, TypeError):
        raise HttpError(502, "Echo endpoint returned an invalid response")
