"""Vérification cryptographique des webhooks DeliveryQR (stdlib uniquement)."""

from __future__ import annotations

import hashlib
import hmac
import time
from collections.abc import Mapping

from .const import (
    HEADER_EVENT,
    HEADER_SIGNATURE,
    LEGACY_HEADER_EVENT,
    LEGACY_HEADER_SIGNATURE,
    WEBHOOK_EVENTS,
    WEBHOOK_MAX_SKEW_SECONDS,
)


def _get_header(headers: Mapping[str, str], name: str) -> str | None:
    target = name.lower()
    for key, value in headers.items():
        if key.lower() == target:
            return value
    return None


def parse_signature_header(header: str) -> tuple[int, str] | None:
    """Parse un en-tête 't=<unix>,v1=<hex>'."""
    if not header:
        return None

    timestamp_raw: str | None = None
    signature_hex: str | None = None

    for part in header.split(","):
        piece = part.strip()
        if "=" not in piece:
            return None
        key, val = piece.split("=", 1)
        key = key.strip().lower()
        val = val.strip()
        if key == "t":
            timestamp_raw = val
        elif key == "v1":
            signature_hex = val.lower()

    if not timestamp_raw or not signature_hex or not timestamp_raw.isdigit():
        return None

    if len(signature_hex) != 64:
        return None

    try:
        bytes.fromhex(signature_hex)
    except ValueError:
        return None

    return int(timestamp_raw), signature_hex


def verify_webhook_signature(
    headers: Mapping[str, str],
    raw_body: bytes | str,
    secret: str,
    *,
    now: int | None = None,
    max_skew_seconds: int = WEBHOOK_MAX_SKEW_SECONDS,
) -> tuple[bool, str]:
    """Vérifie la signature HMAC-SHA256 et la fraîcheur (anti-rejeu 5 min)."""
    if not secret:
        return False, "missing_secret"

    sig_header = _get_header(headers, HEADER_SIGNATURE) or _get_header(headers, LEGACY_HEADER_SIGNATURE)
    if not sig_header:
        return False, "missing_signature"

    parsed = parse_signature_header(sig_header)
    if parsed is None:
        return False, "malformed_signature"

    timestamp, provided_hex = parsed
    current_ts = int(time.time()) if now is None else now
    if abs(current_ts - timestamp) > max_skew_seconds:
        return False, "timestamp_out_of_range"

    body_bytes = raw_body.encode("utf-8") if isinstance(raw_body, str) else raw_body
    signed_payload = f"{timestamp}.".encode("utf-8") + body_bytes
    expected_hex = hmac.new(secret.encode("utf-8"), signed_payload, hashlib.sha256).hexdigest()

    if not hmac.compare_digest(expected_hex, provided_hex):
        return False, "invalid_signature"

    return True, "ok"


def extract_webhook_event(headers: Mapping[str, str], payload: Mapping[str, object]) -> str | None:
    """Extrait et valide le nom d'événement canonique (X-DeliveryQR-Event, X-DQR-Event ou payload)."""
    candidate = (
        _get_header(headers, HEADER_EVENT)
        or _get_header(headers, LEGACY_HEADER_EVENT)
        or payload.get("event")
    )
    if not isinstance(candidate, str):
        return None

    event_name = candidate.strip()
    return event_name if event_name in WEBHOOK_EVENTS else None
