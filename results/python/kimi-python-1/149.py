import requests

from runtime import HttpError


def handle(args, request, response):
    url = "https://pokeapi.co/api/v2/pokemon/pikachu"
    try:
        resp = requests.get(url, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch Pokemon data", url=url, error=str(exc))
        raise HttpError(502, "Failed to fetch Pokemon data from upstream API")

    try:
        data = resp.json()
        first_type_name = data["types"][0]["type"]["name"]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        log("error", "Unexpected Pokemon data structure", error=str(exc))
        raise HttpError(502, "Unexpected data structure returned by upstream API")

    return {"type": first_type_name}
