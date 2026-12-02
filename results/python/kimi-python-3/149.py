import requests
from runtime import HttpError


def handle(args, request, response):
    url = "https://pokeapi.co/api/v2/pokemon/pikachu"

    try:
        api_response = requests.get(url, timeout=30)
        api_response.raise_for_status()
    except requests.RequestException as exc:
        log("error", "Failed to fetch Pokemon data", url=url, error=str(exc))
        raise HttpError(502, f"Failed to fetch Pokemon data: {exc}")

    try:
        data = api_response.json()
    except ValueError:
        raise HttpError(502, "PokeAPI did not return valid JSON")

    try:
        first_type_name = data["types"][0]["type"]["name"]
    except (KeyError, IndexError, TypeError) as exc:
        log("error", "Unexpected Pokemon data structure", error=str(exc))
        raise HttpError(502, "Unexpected data structure in PokeAPI response")

    return first_type_name
