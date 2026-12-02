import requests
from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    try:
        result = requests.get(
            "https://pokeapi.co/api/v2/pokemon/pikachu",
            timeout=15,
        )
        result.raise_for_status()
        pokemon = result.json()
        return pokemon["types"][0]["type"]["name"]
    except requests.RequestException as exc:
        raise HttpError(502, "Could not fetch Pokémon data") from exc
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise HttpError(502, "Unexpected Pokémon data") from exc
