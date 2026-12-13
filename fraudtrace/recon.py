"""Safe, bounded network reconnaissance helpers for FraudTrace."""

from __future__ import annotations

import ipaddress
import json
import re
import socket
import urllib.error
import urllib.request
from datetime import datetime, timezone
from typing import Any


class ReconError(ValueError):
    """Raised when a reconnaissance lookup cannot be completed safely."""


_DOMAIN_RE = re.compile(
    r"(?=.{1,253}\Z)(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)*"
    r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\Z"
)


def normalize_target(target: str) -> tuple[str, str]:
    """Return a canonical domain or IP and its lookup type."""
    value = target.strip().rstrip(".")
    if not value or any(character.isspace() for character in value):
        raise ReconError("Enter a domain name or IP address, not a URL or free-form text.")

    try:
        return str(ipaddress.ip_address(value)), "ip"
    except ValueError:
        pass

    try:
        ascii_domain = value.encode("idna").decode("ascii").lower()
    except UnicodeError as error:
        raise ReconError("The target is not a valid domain name.") from error
    if not _DOMAIN_RE.fullmatch(ascii_domain) or "." not in ascii_domain:
        raise ReconError("Enter a valid domain name or IP address.")
    return ascii_domain, "domain"


def _request_json(url: str, timeout: float) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/rdap+json, application/json",
            "User-Agent": "FraudTrace/1.0 (defensive-investigation-tool)",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, UnicodeDecodeError) as error:
        raise ReconError(f"RDAP lookup failed: {error}") from error
    if not isinstance(payload, dict):
        raise ReconError("RDAP returned an unexpected response.")
    return payload


def lookup_rdap(target: str, timeout: float = 8.0) -> dict[str, Any]:
    """Look up registration data through the RDAP aggregator."""
    canonical, target_type = normalize_target(target)
    endpoint = f"https://rdap.org/{target_type}/{canonical}"
    payload = _request_json(endpoint, timeout)
    raw_events = payload.get("events", [])
    events = [
        {"event": event.get("eventAction"), "date": event.get("eventDate")}
        for event in raw_events if isinstance(raw_events, list)
        if isinstance(event, dict) and event.get("eventAction")
    ]
    raw_status = payload.get("status", [])
    status = [raw_status] if isinstance(raw_status, str) else raw_status
    return {
        "target": canonical,
        "target_type": target_type,
        "source": "RDAP",
        "source_url": endpoint,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "status": status if isinstance(status, list) else [],
        "handle": payload.get("handle"),
        "name": payload.get("name"),
        "ldh_name": payload.get("ldhName"),
        "port43": payload.get("port43"),
        "events": events,
        "entities": [
            entity.get("handle")
            for entity in payload.get("entities", [])
            if isinstance(entity, dict) and entity.get("handle")
        ],
    }


def resolve_dns(target: str) -> dict[str, Any]:
    """Resolve A/AAAA records without performing port or service scans."""
    canonical, target_type = normalize_target(target)
    if target_type == "ip":
        addresses = [canonical]
    else:
        try:
            addresses = sorted(
                {
                    result[4][0]
                    for result in socket.getaddrinfo(
                        canonical, None, type=socket.SOCK_STREAM
                    )
                }
            )
        except socket.gaierror as error:
            raise ReconError(f"DNS resolution failed: {error}") from error
    return {
        "target": canonical,
        "source": "Local DNS resolver",
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "addresses": addresses,
    }


def lookup_whois(target: str, timeout: float = 8.0) -> dict[str, Any]:
    """Query IANA WHOIS as a best-effort fallback when RDAP is unavailable."""
    canonical, _ = normalize_target(target)
    try:
        with socket.create_connection(("whois.iana.org", 43), timeout=timeout) as connection:
            connection.sendall(f"{canonical}\r\n".encode("ascii"))
            chunks: list[bytes] = []
            while True:
                chunk = connection.recv(4096)
                if not chunk:
                    break
                chunks.append(chunk)
    except (OSError, UnicodeEncodeError) as error:
        raise ReconError(f"WHOIS lookup failed: {error}") from error

    raw = b"".join(chunks).decode("utf-8", errors="replace").strip()
    if not raw:
        raise ReconError("WHOIS returned an empty response.")
    return {
        "target": canonical,
        "source": "WHOIS (IANA)",
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "raw": raw,
    }
