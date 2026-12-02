import requests


def handle(args, request, response):
    url = (
        "http://localhost:5000/magic/modules/fine-tune-hyperlambda/"
        "generator-eval/fixtures/echo"
    )
    payload = {key: args[key] for key in ("status", "price") if key in args}
    result = requests.patch(url, json=payload)
    result.raise_for_status()
    body = result.json()["body"]
    return {"count": len(body), "status": body.get("status")}
