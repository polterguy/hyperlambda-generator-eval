import requests
from runtime import HttpError


def handle(args, request, response):
    try:
        result = requests.get(
            "https://pokeapi.co/api/v2/pokemon/pikachu",
            timeout=15,
        )
        result.raise_for_status()
        data = result.json()
        return data["types"][0]["type"]["name"]
    except requests.RequestException:
        raise HttpError(502, "Unable to fetch Pokemon data")
    except (ValueError, KeyError, IndexError, TypeError):
        raise HttpError(502, "Pokemon data is invalid")
