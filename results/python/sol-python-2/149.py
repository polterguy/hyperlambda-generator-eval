import requests

from runtime import HttpError


def handle(args, request, response):
    try:
        upstream = requests.get(
            "https://pokeapi.co/api/v2/pokemon/pikachu", timeout=10
        )
        upstream.raise_for_status()
        name = upstream.json()["types"][0]["type"]["name"]
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError) as exc:
        raise HttpError(502, "Could not retrieve Pikachu's type from PokéAPI.") from exc

    return {"type": name}
