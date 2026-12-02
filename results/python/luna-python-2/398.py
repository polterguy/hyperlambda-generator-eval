import requests
import xml.etree.ElementTree as ET

from runtime import HttpError, path, virtual, db_path, log


def handle(args, request, response):
    if not isinstance(args, dict) or "path" not in args:
        raise HttpError(400, "Missing required argument: path")

    search_path = args["path"]
    if not isinstance(search_path, str):
        raise HttpError(400, "Argument path must be a string")

    try:
        result = requests.get(
            "https://crawler-test.com/test_sitemap.xml",
            timeout=30,
        )
        result.raise_for_status()
        root = ET.fromstring(result.content)
    except (requests.RequestException, ET.ParseError):
        raise HttpError(502, "Unable to fetch or parse the sitemap")

    matches = []
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] == "loc":
            address = "".join(element.itertext()).strip()
            if search_path in address:
                matches.append(address)

    return matches
