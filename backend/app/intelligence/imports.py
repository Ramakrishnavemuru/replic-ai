"""Single-hop public connections. Resolve once per hop and dial the approved numeric address."""

import html
import http.client
import ipaddress
import json
import re
import socket
import ssl
import time
from urllib.parse import quote, urljoin, urlsplit, urlunsplit

from fastapi import HTTPException

DOI = r"10\.\d{4,9}/[-._;()/:a-zA-Z0-9]+"
MANUAL = " Upload an authorized local copy instead."


def normalize(value):
    if not value:
        return None
    value = (
        re.sub(
            r"^(?:doi:\s*|https?://(?:dx\.)?doi\.org/)",
            "",
            value.strip(),
            flags=re.IGNORECASE,
        )
        .lower()
        .rstrip(".,")
    )
    if len(value) > 256 or not re.fullmatch(DOI, value):
        raise ValueError("Invalid DOI")
    return value


def parse_url(url):
    try:
        p = urlsplit(url)
        if (
            len(url) > 2048
            or not url.isascii()
            or re.search(r"[\s\\\x00-\x1f\x7f]", url)
            or p.scheme not in ("http", "https")
            or not p.hostname
            or p.username is not None
            or "%" in p.hostname
            or p.port not in (None, 443 if p.scheme == "https" else 80)
        ):
            raise ValueError
    except ValueError:
        raise HTTPException(422, "Use a public HTTP or HTTPS URL on a standard port")
    return p


def resolve(host, port):
    ips = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    if not ips:
        raise HTTPException(422, "Could not resolve source")
    for _, _, _, _, addr in ips:
        ip = ipaddress.ip_address(addr[0])
        if (
            not ip.is_global
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_unspecified
            or ip.is_private
            or (
                ip.version == 6
                and (
                    ip.ipv4_mapped
                    or ip.sixtofour
                    or ip.teredo
                    or ip not in ipaddress.ip_network("2000::/3")
                )
            )
            or (ip.version == 4 and ip in ipaddress.ip_network("192.0.0.0/24"))
            or str(ip) in {"168.63.129.16", "100.100.100.200"}
        ):
            raise HTTPException(422, "Only public Internet destinations are allowed")
    return ips[0]


def connect(p, timeout):
    tls = p.scheme == "https"
    port = 443 if tls else 80
    family, kind, proto, _, address = resolve(p.hostname, port)
    conn = http.client.HTTPConnection(p.hostname, port, timeout=timeout)
    sock = socket.socket(family, kind, proto)
    try:
        sock.settimeout(timeout)
        sock.connect(address)
        conn.sock = (
            ssl.create_default_context().wrap_socket(sock, server_hostname=p.hostname)
            if tls
            else sock
        )
        conn.auto_open = False
        return conn
    except Exception:
        sock.close()
        raise


def fetch(url, limit):
    deadline = time.monotonic() + 35
    try:
        for _ in range(5):
            p = parse_url(url)
            if time.monotonic() >= deadline:
                raise TimeoutError
            conn = connect(p, min(10, deadline - time.monotonic()))
            try:
                conn.request(
                    "GET",
                    urlunsplit(("", "", p.path or "/", p.query, "")),
                    headers={
                        "User-Agent": "ReplicAI-Lab/1.0",
                        "Accept-Encoding": "identity",
                        "Connection": "close",
                    },
                )
                with conn.getresponse() as response:
                    if response.status in (
                        301,
                        302,
                        303,
                        307,
                        308,
                    ) and response.getheader("Location"):
                        url = urljoin(url, response.getheader("Location"))
                        if p.scheme == "https" and parse_url(url).scheme != "https":
                            raise HTTPException(422, "Insecure redirect blocked")
                        continue
                    if response.status != 200:
                        raise HTTPException(
                            422,
                            f"Publisher returned HTTP {response.status}. Access may be restricted."
                            + MANUAL,
                        )
                    if int(response.getheader("Content-Length", "0")) > limit:
                        raise HTTPException(413, "Download exceeds size limit")
                    data = bytearray()
                    while True:
                        if time.monotonic() > deadline:
                            raise TimeoutError
                        block = response.read1(65536)
                        if not block:
                            return bytes(data)
                        data.extend(block)
                        if len(data) > limit:
                            raise HTTPException(413, "Download exceeds size limit")
            finally:
                conn.close()
        raise HTTPException(422, "Too many redirects." + MANUAL)
    except (OSError, ValueError, http.client.HTTPException) as exc:
        raise HTTPException(422, "Public download failed or timed out." + MANUAL) from exc


def lookup(doi):
    try:
        doi = normalize(doi)
        if not doi:
            raise ValueError
        work = json.loads(
            fetch("https://api.crossref.org/works/" + quote(doi, safe=""), 2_000_000)
        )["message"]
        year = (work.get("published") or {}).get("date-parts", [[None]])[0][0]
        return dict(
            doi=doi,
            title=(work.get("title") or [""])[0][:300],
            authors=[
                " ".join(filter(None, [a.get("given"), a.get("family") or a.get("name")]))[:300]
                for a in work.get("author", [])[:100]
            ],
            venue=(work.get("container-title") or [""])[0][:500],
            year=int(year) if year else None,
            abstract=html.unescape(re.sub("<[^>]*>", "", work.get("abstract", "")))[:30000],
            pdf_url=next(
                (
                    link["URL"]
                    for link in work.get("link", [])
                    if link.get("content-type") == "application/pdf"
                ),
                None,
            ),
        )
    except (ValueError, KeyError, IndexError, TypeError, AttributeError) as exc:
        raise HTTPException(422, "Crossref metadata unavailable. Check the DOI.") from exc


def download(value, limit):
    metadata = {}
    url = value
    if re.match(r"^(?:10\.|doi:|https?://(?:dx\.)?doi\.org/)", value, re.IGNORECASE):
        try:
            doi = normalize(value)
        except ValueError as exc:
            raise HTTPException(422, "Invalid DOI") from exc
        try:
            metadata = lookup(doi)
        except HTTPException:
            metadata = {"doi": doi}
        url = metadata.pop("pdf_url", None) or "https://doi.org/" + doi
    p = parse_url(url)
    if p.hostname in (
        "arxiv.org",
        "www.arxiv.org",
        "export.arxiv.org",
    ) and p.path.startswith(("/abs/", "/pdf/")):
        url = "https://arxiv.org/pdf/" + p.path.split("/", 2)[2].removesuffix(".pdf")
    content = fetch(url, limit)
    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            422,
            "No public PDF returned. This may be a landing page or paywall." + MANUAL,
        )
    return content, url.split("?")[0].split("#")[0], metadata
