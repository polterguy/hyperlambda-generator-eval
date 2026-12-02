from runtime import HttpError, path, virtual, db_path, log
import requests


def handle(args, request, response):
    url = (
        "http://localhost:5000/magic/modules/"
        "fine-tune-hyperlambda/generator-eval/fixtures/echo"
    )
    payload = {
        "customer": {"name": "Ada"},
        "items": [
            {"sku": "A-1", "qty": 2},
            {"sku": "B-7", "qty": 1},
        ],
    }

    try:
        resp = requests.post(url, json=payload, timeout=30)
    except requests.RequestException as exc:
        log("error", "echo endpoint request failed", error=str(exc))
        raise HttpError(502, "Failed to reach the echo endpoint")

    if resp.status_code >= 400:
        log("error", "echo endpoint returned an error", status=resp.status_code)
        raise HttpError(502, f"Echo endpoint returned status {resp.status_code}")

    echoed = resp.json()
    body = echoed.get("body", {})

    customer_name = body.get("customer", {}).get("name")
    items = body.get("items", [])

    log("info", "echo response received", verb=echoed.get("verb"), customer=customer_name, items=len(items))

    return {
        "customer": customer_name,
        "items": len(items),
    }
