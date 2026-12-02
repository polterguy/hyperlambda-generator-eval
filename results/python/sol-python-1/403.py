import http.client
import ipaddress
import socket
from urllib.parse import quote, urljoin, urlsplit
from xml.etree import ElementTree

from bs4 import BeautifulSoup

from runtime import HttpError


_TIMEOUT = 15
_MAX_DOWNLOAD = 64 * 1024 * 1024
_REDIRECTS = {301, 302, 303, 307, 308}


def _split_url(url, status):
    try:
        if not isinstance(url, str) or any(ord(c) < 32 for c in url):
            raise ValueError
        parts = urlsplit(url)
        if (
            parts.scheme not in {"http", "https"}
            or not parts.hostname
            or parts.username is not None
            or parts.password is not None
            or parts.port == 0
        ):
            raise ValueError
        return parts
    except ValueError:
        raise HttpError(status, "Expected an absolute HTTP or HTTPS URL.") from None


def _public_address(address):
    ip = ipaddress.ip_address(address)
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped
    return ip.is_global and not ip.is_multicast


def _download(url, invalid_status=502):
    for _ in range(11):
        parts = _split_url(url, invalid_status)
        secure = parts.scheme == "https"
        port = parts.port or (443 if secure else 80)
        connection = None
        try:
            host = parts.hostname.encode("idna").decode("ascii")
            addresses = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
            # Connect only to addresses already checked, including after redirects.
            addresses = [
                (family, kind, protocol, address)
                for family, kind, protocol, _, address in addresses
                if _public_address(address[0])
            ]
            if not addresses:
                raise HttpError(invalid_status, "The URL must resolve to a public address.")

            def connect(_destination, timeout, _source_address):
                for family, kind, protocol, address in addresses:
                    sock = socket.socket(family, kind, protocol)
                    try:
                        sock.settimeout(timeout)
                        sock.connect(address)
                        return sock
                    except OSError:
                        sock.close()
                raise OSError("Could not connect to the destination.")

            connection_class = (
                http.client.HTTPSConnection if secure else http.client.HTTPConnection
            )
            connection = connection_class(host, port, timeout=_TIMEOUT)
            connection._create_connection = connect
            target = quote(parts.path or "/", safe="/%:@!$&'()*+,;=-._~")
            if parts.query:
                target += "?" + quote(parts.query, safe="/?%:@!$&'()*+,;=-._~")
            connection.request("GET", target, headers={"Accept-Encoding": "identity"})
            result = connection.getresponse()
            if result.status in _REDIRECTS:
                location = result.getheader("Location")
                if not location:
                    raise HttpError(502, "A redirect did not specify a destination.")
                url = urljoin(url, location)
                invalid_status = 502
                continue
            if not 200 <= result.status < 300:
                raise HttpError(502, f"A download returned HTTP {result.status}.")
            body = result.read(_MAX_DOWNLOAD + 1)
            if len(body) > _MAX_DOWNLOAD:
                raise HttpError(502, "A downloaded document exceeded the size limit.")
            return body, result.headers.get_content_charset()
        except (OSError, http.client.HTTPException, UnicodeError, ValueError):
            raise HttpError(502, "Could not download the requested document.") from None
        finally:
            if connection is not None:
                connection.close()
    raise HttpError(502, "A download exceeded the redirect limit.")


def _locations(body, root_name, entry_name):
    try:
        root = ElementTree.fromstring(body)
    except (ElementTree.ParseError, LookupError, ValueError):
        raise HttpError(502, "A downloaded sitemap document is not valid XML.") from None
    namespace, _, local_name = root.tag.rpartition("}")
    if local_name != root_name:
        raise HttpError(502, f"Expected an XML {root_name} element.")
    prefix = namespace + "}" if namespace else ""
    for entry in root.iterfind(prefix + entry_name):
        for loc in entry.iterfind(prefix + "loc"):
            address = (loc.text or "").strip()
            if address:
                yield address


def handle(args, request, response):
    url = args.get("url")
    if not isinstance(url, str) or not url.strip():
        raise HttpError(400, "url is required and must be a non-empty string.")

    index, _ = _download(url.strip(), invalid_status=400)
    pages = []
    for sitemap_url in _locations(index, "sitemapindex", "sitemap"):
        sitemap, _ = _download(sitemap_url)
        for page_url in _locations(sitemap, "urlset", "url"):
            html, charset = _download(page_url)
            title = BeautifulSoup(html, "html.parser", from_encoding=charset).find("title")
            pages.append({
                "url": page_url,
                "title": title.get_text() if title is not None else "",
            })
    return pages
