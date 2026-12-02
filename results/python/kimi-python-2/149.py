import requests
from runtime import HttpError


def handle(args, request, response):
    url = "https://pokeapi.co/api/v2/pokemon/pikachu"
    try:
        resp = requests.get(url, timeout=30)
    except requests.RequestException as exc:
        raise HttpError(502, f"Failed to fetch Pokemon data: {exc}")
    if resp.status_code != 200:
        raise HttpError(502, f"Failed to fetch Pokemon data: HTTP {resp.status_code}")
    try:
        data = resp.json()
        type_name = data["types"][0]["type"]["name"]
    except (ValueError, KeyError, IndexError, TypeError):
        raise HttpError(502, "Unexpected response structure from Pokemon API")
    return {"type": type_name}
