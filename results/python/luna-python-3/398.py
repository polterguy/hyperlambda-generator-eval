import requests
import xml.etree.ElementTree as ET

from runtime import HttpError


def handle(args, request, response):
    if "path" not in args or not isinstance(args["path"], str):
        raise HttpError(400, '"path" is required and must be a string')

    try:
        result = requests.get(
            "https://crawler-test.com/test_sitemap.xml",
            timeout=20,
        )
        result.raise_for_status()
        root = ET.fromstring(result.content)
    except requests.RequestException:
        raise HttpError(502, "Unable to download the sitemap")
    except ET.ParseError:
        raise HttpError(502, "Unable to parse the sitemap")

    substring = args["path"]
    return [
        element.text.strip()
        for element in root.iter()
        if element.tag.rsplit("}", 1)[-1] == "loc"
        and element.text
        and substring in element.text.strip()
    ]
