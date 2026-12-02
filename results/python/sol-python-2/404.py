import http.client
import ipaddress
import socket
import ssl
from urllib.parse import quote, urljoin, urlsplit

from lxml import etree
from runtime import HttpError


_MAX_BYTES = 52_428_800
_REDIRECTS = {301, 302, 303, 307, 308}


def _parse_url(value):
    if not isinstance(value, str) or not value or any(
        char.isspace() or ord(char) < 32 or ord(char) == 127 for char in value
    ):
        raise HttpError(400, "url must be an absolute HTTP or HTTPS URL.")
    try:
        parts = urlsplit(value)
        if (
            parts.scheme not in ("http", "https")
            or not parts.hostname
            or parts.username is not None
            or parts.password is not None
            or "\\" in parts.netloc
            or "%" in parts.hostname
        ):
            raise ValueError
        host = parts.hostname.encode("idna").decode("ascii")
        port = parts.port
        if port is None:
            port = 443 if parts.scheme == "https" else 80
        if port == 0:
            raise ValueError
        target = quote(parts.path or "/", safe="/%:@!$&'()*+,;=-._~")
        if parts.query:
            target += "?" + quote(parts.query, safe="/?%:@!$&'()*+,;=-._~")
        return parts.scheme, host, port, target
    except ValueError:
        raise HttpError(400, "url must be an absolute HTTP or HTTPS URL.") from None


def _public_address(host, port):
    results = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    if not results:
        raise OSError("No addresses found")
    for _, _, _, _, address in results:
        ip = ipaddress.ip_address(address[0])
        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
            ip = ip.ipv4_mapped
        if not ip.is_global or ip.is_multicast:
            raise HttpError(400, "The sitemap URL must resolve to a public address.")
    return results[0][4][0]


def _download(url):
    try:
        for _ in range(6):
            scheme, host, port, target = _parse_url(url)
            address = _public_address(host, port)
            if scheme == "https":
                connection = http.client.HTTPSConnection(
                    host, port, timeout=10, context=ssl.create_default_context()
                )
            else:
                connection = http.client.HTTPConnection(host, port, timeout=10)

            # Connect to the validated IP without resolving the hostname again.
            # HTTPS still uses the original hostname for TLS verification.
            connection._create_connection = (
                lambda _destination, timeout, source_address:
                socket.create_connection((address, port), timeout, source_address)
            )
            try:
                connection.request("GET", target, headers={"Accept-Encoding": "identity"})
                upstream = connection.getresponse()
                if upstream.status in _REDIRECTS:
                    location = upstream.getheader("Location")
                    if not location:
                        raise HttpError(502, "The sitemap redirect has no destination.")
                    url = urljoin(url, location)
                    continue
                if not 200 <= upstream.status < 300:
                    raise HttpError(502, "The sitemap server returned an unsuccessful status.")
                data = upstream.read(_MAX_BYTES + 1)
                if len(data) > _MAX_BYTES:
                    raise HttpError(502, "The sitemap exceeds the size limit.")
                return data
            finally:
                connection.close()
    except (OSError, http.client.HTTPException):
        raise HttpError(502, "Could not download the sitemap.") from None
    raise HttpError(502, "The sitemap URL redirected too many times.")


def handle(args, request, response):
    if "url" not in args:
        raise HttpError(400, "url is required.")

    data = _download(args["url"])
    parser = etree.XMLParser(
        resolve_entities=False, load_dtd=False, no_network=True, remove_comments=True
    )
    try:
        root = etree.fromstring(data, parser)
    except etree.XMLSyntaxError:
        raise HttpError(422, "The sitemap is not valid XML.") from None
    if root.getroottree().docinfo.doctype:
        raise HttpError(422, "Sitemaps with a document type declaration are not supported.")

    namespace = etree.QName(root).namespace
    prefix = f"{{{namespace}}}" if namespace else ""
    pages = secure = 0
    for entry in root.iterchildren(tag=prefix + "url"):
        pages += 1
        location = entry.findtext(prefix + "loc", default="")
        if location.strip().startswith("https://"):
            secure += 1

    return {"pages": pages, "secure": secure}
