from xml.etree import ElementTree

import requests
from runtime import HttpError


def handle(args, request, response):
    value = args.get("path")
    if not isinstance(value, str):
        raise HttpError(400, "A string argument named 'path' is required.")

    try:
        result = requests.get(
            "https://crawler-test.com/test_sitemap.xml",
            timeout=30,
        )
        result.raise_for_status()
        root = ElementTree.fromstring(result.content)
    except requests.RequestException:
        raise HttpError(502, "Could not download the sitemap.")
    except ElementTree.ParseError:
        raise HttpError(502, "The sitemap contains invalid XML.")

    return [
        (element.text or "").strip()
        for element in root.iter()
        if element.tag.rsplit("}", 1)[-1] == "loc"
        and value in (element.text or "").strip()
    ]
