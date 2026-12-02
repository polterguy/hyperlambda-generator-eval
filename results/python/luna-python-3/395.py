from runtime import HttpError, path, virtual, db_path, log

import requests
from lxml import etree


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "A valid url string is required.")

    url = url.strip()
    if not url.lower().startswith(("http://", "https://")):
        raise HttpError(400, "The url must use HTTP or HTTPS.")

    try:
        result = requests.get(url, timeout=30)
        result.raise_for_status()
    except requests.RequestException:
        raise HttpError(502, "Unable to download the sitemap.")

    parser = etree.XMLParser(
        resolve_entities=False,
        no_network=True,
        load_dtd=False,
        recover=False,
    )
    try:
        root = etree.fromstring(result.content, parser=parser)
        if root.getroottree().docinfo.doctype:
            raise HttpError(400, "Sitemaps containing a document type declaration are not allowed.")
    except HttpError:
        raise
    except etree.XMLSyntaxError:
        raise HttpError(400, "The downloaded document is not valid XML.")

    def local_name(element):
        return etree.QName(element).localname

    if local_name(root) != "urlset":
        raise HttpError(400, "The XML document does not contain a urlset.")

    locations = []
    for url_element in root:
        if local_name(url_element) != "url":
            continue
        for child in url_element:
            if local_name(child) == "loc":
                locations.append("".join(child.itertext()).strip())

    return locations
