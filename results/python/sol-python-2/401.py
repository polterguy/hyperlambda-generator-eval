import gzip
import http.client
import io
import ipaddress
import socket
import ssl
import zlib
from urllib.parse import quote, urljoin, urlsplit

from lxml import etree
from runtime import HttpError


_MAX_SIZE = 50 * 1024 * 1024
_TIMEOUT = 15
_MAX_REDIRECTS = 5
_NAMESPACE = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
_TLS_CONTEXT = ssl.create_default_context()


def _parse_address(address, error_status):
    try:
        if not address or any(ord(char) <= 32 or ord(char) == 127 for char in address):
            raise ValueError
        parts = urlsplit(address)
        if (
            parts.scheme not in ("http", "https")
            or not parts.hostname
            or parts.username is not None
            or parts.password is not None
        ):
            raise ValueError
        host = parts.hostname.encode("idna").decode("ascii")
        port = parts.port
        if port is None:
            port = 443 if parts.scheme == "https" else 80
        if port == 0:
            raise ValueError
    except (ValueError, UnicodeError):
        raise HttpError(error_status, "Expected a valid HTTP or HTTPS sitemap URL.") from None
    return parts, host, port


def _public_addresses(host, port, error_status):
    try:
        endpoints = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except OSError:
        raise HttpError(502, "Could not resolve the sitemap host.") from None
    for _, _, _, _, sockaddr in endpoints:
        address = ipaddress.ip_address(sockaddr[0])
        if isinstance(address, ipaddress.IPv6Address) and address.ipv4_mapped:
            address = address.ipv4_mapped
        if not address.is_global or address.is_multicast or address.is_reserved:
            raise HttpError(error_status, "The sitemap host must have public IP addresses.")
    return endpoints


def _connect_to(endpoints, timeout, source_address):
    last_error = OSError("No address available")
    for family, kind, protocol, _, sockaddr in endpoints:
        with_socket = socket.socket(family, kind, protocol)
        try:
            with_socket.settimeout(timeout)
            if source_address is not None:
                with_socket.bind(source_address)
            with_socket.connect(sockaddr)
            return with_socket
        except OSError as exc:
            with_socket.close()
            last_error = exc
    raise last_error


def _download(address, error_status):
    for _ in range(_MAX_REDIRECTS + 1):
        parts, host, port = _parse_address(address, error_status)
        endpoints = _public_addresses(host, port, error_status)
        if parts.scheme == "https":
            connection = http.client.HTTPSConnection(
                host, port, timeout=_TIMEOUT, context=_TLS_CONTEXT
            )
        else:
            connection = http.client.HTTPConnection(host, port, timeout=_TIMEOUT)

        # Connect to the checked addresses without a second DNS lookup.
        connection._create_connection = (
            lambda _address, timeout, source_address: _connect_to(
                endpoints, timeout, source_address
            )
        )
        target = quote(parts.path or "/", safe="/%:@!$&'()*+,;=-._~")
        if parts.query:
            target += "?" + quote(parts.query, safe="/?%:@!$&'()*+,;=-._~")
        try:
            connection.request("GET", target, headers={"Accept-Encoding": "identity"})
            with connection.getresponse() as remote:
                if remote.status in (301, 302, 303, 307, 308):
                    location = remote.getheader("Location")
                    if not location:
                        raise HttpError(502, "The sitemap server returned an invalid redirect.")
                    address = urljoin(address, location)
                    error_status = 502
                    continue
                if remote.status != 200:
                    raise HttpError(502, f"The sitemap server returned HTTP {remote.status}.")
                data = remote.read(_MAX_SIZE + 1)
        except (OSError, http.client.HTTPException, ValueError):
            raise HttpError(502, "Could not download the sitemap.") from None
        finally:
            connection.close()

        if len(data) <= _MAX_SIZE and data.startswith(b"\x1f\x8b"):
            try:
                with gzip.GzipFile(fileobj=io.BytesIO(data)) as compressed:
                    data = compressed.read(_MAX_SIZE + 1)
            except (OSError, EOFError, zlib.error):
                raise HttpError(502, "The sitemap contains invalid gzip data.") from None
        if len(data) > _MAX_SIZE:
            raise HttpError(502, "The sitemap exceeds the 50 MiB size limit.")
        return data, address

    raise HttpError(502, "The sitemap server returned too many redirects.")


def _load(address, error_status=502):
    data, final_address = _download(address, error_status)
    parser = etree.XMLParser(
        resolve_entities=False, load_dtd=False, no_network=True, collect_ids=False
    )
    try:
        root = etree.fromstring(data, parser)
    except etree.XMLSyntaxError:
        raise HttpError(502, "The sitemap is not valid XML.") from None
    if root.getroottree().docinfo.doctype:
        raise HttpError(502, "Sitemaps must not contain a document type declaration.")

    namespace = _NAMESPACE if root.tag.startswith(_NAMESPACE) else ""
    if root.tag not in (namespace + "sitemapindex", namespace + "urlset"):
        raise HttpError(502, "The document is not a sitemap or sitemap index.")
    return root, namespace, final_address


def _locations(root, namespace, entry_name):
    for entry in root.iterchildren(namespace + entry_name):
        for location in entry.iterchildren(namespace + "loc"):
            address = (location.text or "").strip()
            if address:
                yield address


def handle(args, request, response):
    address = args.get("url")
    if not isinstance(address, str) or not address.strip():
        raise HttpError(400, "The url argument is required and must be a nonempty string.")

    root, namespace, final_address = _load(address.strip(), 400)
    if root.tag == namespace + "urlset":
        return list(_locations(root, namespace, "url"))

    pages = []
    for location in _locations(root, namespace, "sitemap"):
        try:
            child_address = urljoin(final_address, location)
        except ValueError:
            raise HttpError(502, "The sitemap index contains an invalid URL.") from None
        child, child_namespace, _ = _load(child_address)
        if child.tag != child_namespace + "urlset":
            raise HttpError(502, "A sitemap index entry did not point to a urlset.")
        pages.extend(_locations(child, child_namespace, "url"))
    return pages
