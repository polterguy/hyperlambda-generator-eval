import http.client
import ipaddress
import socket
from urllib.parse import quote, urljoin, urlsplit

from bs4 import BeautifulSoup
from runtime import HttpError


_TIMEOUT = 8
_MAX_BYTES = 5 * 1024 * 1024
_MAX_REDIRECTS = 5


def _parse_url(url):
    if not isinstance(url, str) or not url or any(
        ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in url
    ):
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL.")
    try:
        parts = urlsplit(url)
        if (
            parts.scheme not in {"http", "https"}
            or not parts.hostname
            or parts.username is not None
            or "\\" in parts.netloc
            or "%" in parts.hostname
        ):
            raise ValueError
        host = parts.hostname.encode("idna").decode("ascii")
        port = parts.port
        if port == 0:
            raise ValueError
    except (ValueError, UnicodeError):
        raise HttpError(400, "url must be a valid HTTP or HTTPS URL.") from None

    target = quote(parts.path or "/", safe="/%:@!$&'()*+,;=-._~")
    if parts.query:
        target += "?" + quote(parts.query, safe="/?%:@!$&'()*+,;=-._~[]")
    return parts.scheme, host, port or (443 if parts.scheme == "https" else 80), target


def _connect(scheme, host, port):
    addresses = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    public_addresses = []
    for family, socktype, proto, _, address in addresses:
        ip = ipaddress.ip_address(address[0])
        if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
            ip = ip.ipv4_mapped
        if ip.is_global and not ip.is_multicast and not ip.is_reserved:
            public_addresses.append((family, socktype, proto, address))
    if not public_addresses:
        raise HttpError(400, "url must resolve to a public IP address.")

    def dial(_address, timeout, source_address=None):
        # Connect to a checked address without resolving the hostname again.
        # The original hostname is still used for Host and TLS verification.
        last_error = None
        for family, socktype, proto, address in public_addresses:
            sock = socket.socket(family, socktype, proto)
            try:
                sock.settimeout(timeout)
                sock.connect(address)
                return sock
            except OSError as exc:
                sock.close()
                last_error = exc
        raise last_error

    connection_type = (
        http.client.HTTPSConnection if scheme == "https" else http.client.HTTPConnection
    )
    connection = connection_type(host, port, timeout=_TIMEOUT)
    connection._create_connection = dial
    return connection


def handle(args, request, response):
    url = args.get("url")
    for hop in range(_MAX_REDIRECTS + 1):
        scheme, host, port, target = _parse_url(url)
        try:
            conn = _connect(scheme, host, port)
            try:
                conn.request("GET", target, headers={"Accept": "text/html"})
                page = conn.getresponse()
                if page.status in {301, 302, 303, 307, 308}:
                    location = page.getheader("Location")
                    if not location or hop == _MAX_REDIRECTS:
                        raise HttpError(502, "Could not follow the page redirect.")
                    try:
                        url = urljoin(url, location)
                    except ValueError:
                        raise HttpError(502, "The page returned an invalid redirect.") from None
                    continue
                if not 200 <= page.status < 300:
                    raise HttpError(502, f"The page returned HTTP {page.status}.")
                charset = page.headers.get_content_charset()
                html = page.read(_MAX_BYTES + 1)
            finally:
                conn.close()
        except TimeoutError:
            raise HttpError(504, "The page request timed out.") from None
        except (OSError, http.client.HTTPException):
            raise HttpError(502, "Could not download the page.") from None

        if len(html) > _MAX_BYTES:
            raise HttpError(502, "The page is too large.")
        title = BeautifulSoup(html, "html.parser", from_encoding=charset).find("title")
        return title.get_text() if title is not None else ""
