import requests

from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://pokeapi.co/api/v2/pokemon/pikachu", timeout=10
        )
        result.raise_for_status()
        name = result.json()["types"][0]["type"]["name"]
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError):
        raise HttpError(502, "Could not retrieve Pikachu's type.") from None

    if not isinstance(name, str) or not name:
        raise HttpError(502, "PokéAPI returned an invalid type name.")

    return {"type": name}
