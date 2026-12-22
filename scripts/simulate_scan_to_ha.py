#!/usr/bin/env python3
"""Simulation locale de bout en bout : scan DeliveryQR réussi → remontée dans Home Assistant.

Ce script n'exige ni compte externe, ni serveur Home Assistant, ni secret réel.
Il utilise uniquement la bibliothèque standard Python et les vrais modules
`custom_components/deliveryqr/const.py` et `webhook.py` du dépôt.

Usage :
    python3 scripts/simulate_scan_to_ha.py
"""

from __future__ import annotations

import hashlib
import hmac
import importlib.util
import json
import sys
import time
import types
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMPONENT_DIR = ROOT / "custom_components" / "deliveryqr"


def _load_component_modules():
    """Charge const.py et webhook.py sans installer Home Assistant."""
    pkg = types.ModuleType("deliveryqr")
    pkg.__path__ = [str(COMPONENT_DIR)]
    sys.modules.setdefault("deliveryqr", pkg)

    const_spec = importlib.util.spec_from_file_location("deliveryqr.const", COMPONENT_DIR / "const.py")
    assert const_spec and const_spec.loader
    const = importlib.util.module_from_spec(const_spec)
    sys.modules["deliveryqr.const"] = const
    const_spec.loader.exec_module(const)

    wh_spec = importlib.util.spec_from_file_location("deliveryqr.webhook", COMPONENT_DIR / "webhook.py")
    assert wh_spec and wh_spec.loader
    webhook = importlib.util.module_from_spec(wh_spec)
    sys.modules["deliveryqr.webhook"] = webhook
    wh_spec.loader.exec_module(webhook)

    return const, webhook


def sign_deliveryqr_payload(raw_body: str, secret: str, timestamp: int) -> str:
    """Reproduit exactement la signature HMAC-SHA256 de HaWebhookDispatcher.php."""
    digest = hmac.new(
        secret.encode("utf-8"),
        f"{timestamp}.{raw_body}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return f"t={timestamp},v1={digest}"


@dataclass
class MockHomeAssistant:
    """Simule le bus d'événements HA et les entités exposées par DeliveryQR."""

    bus_events: list[tuple[str, dict]] = field(default_factory=list)
    scan_history: list[dict] = field(default_factory=list)
    daily_status: str = "present"
    daily_message: str = ""

    def async_fire(self, event_type: str, event_data: dict) -> None:
        self.bus_events.append((event_type, event_data))
        if event_data.get("event") in ("qr.scan_succeeded", "delivery.completed"):
            self.scan_history.insert(0, {"action": event_data["event"], "at": event_data["at"]})

    def set_daily_status(self, status: str) -> None:
        if status not in ("present", "absent"):
            raise ValueError("status doit être present ou absent")
        self.daily_status = status

    def set_daily_message(self, message: str, max_len: int = 60) -> None:
        self.daily_message = message.strip()[:max_len]

    def receive_webhook(self, webhook_mod, const_mod, secret: str, headers: dict[str, str], raw_body: str, now: int) -> tuple[bool, str]:
        """Miroir exact de async_handle_webhook() dans __init__.py."""
        ok, reason = webhook_mod.verify_webhook_signature(headers, raw_body, secret, now=now)
        if not ok:
            return False, reason

        try:
            payload = json.loads(raw_body)
        except ValueError:
            return False, "invalid_json"

        if not isinstance(payload, dict):
            return False, "invalid_payload"

        event_name = webhook_mod.extract_webhook_event(headers, payload)
        if event_name is None:
            return False, "unknown_event"

        self.async_fire(const_mod.HA_BUS_EVENT, {**payload, "event": event_name})
        return True, event_name

    def snapshot_entities(self) -> dict[str, object]:
        last_scan = self.scan_history[0]["at"] if self.scan_history else None
        return {
            "sensor.deliveryqr_dernier_scan": last_scan,
            "sensor.deliveryqr_scans_day_1_j": len(self.scan_history),
            "binary_sensor.deliveryqr_scan_recent_10_min": "on" if self.scan_history else "off",
            "binary_sensor.deliveryqr_statut_du_jour_present": "on" if self.daily_status == "present" else "off",
            "select.deliveryqr_statut_du_jour": self.daily_status,
            "text.deliveryqr_message_du_jour": self.daily_message,
        }


def main() -> int:
    const, webhook = _load_component_modules()
    secret = "demo-local-secret-not-for-prod"
    now = int(time.time())
    now_iso = datetime.fromtimestamp(now, tz=timezone.utc).isoformat()
    hass = MockHomeAssistant()

    print("=== Simulation DeliveryQR → Home Assistant ===\n")
    print("État initial des entités HA :", json.dumps(hass.snapshot_entities(), ensure_ascii=False))

    # 1. Scan réussi (payload identique à HaWebhookDispatcher::dispatchEvent)
    scenarios = [
        (
            "Scan QR réussi (accès validé)",
            "qr.scan_succeeded",
            {"event": "qr.scan_succeeded", "house_id": 42, "at": now_iso, "source": "simulation"},
            now,
            secret,
            None,
        ),
        (
            "Colis déposé",
            "delivery.completed",
            {"event": "delivery.completed", "house_id": 42, "action": "delivered", "at": now_iso},
            now,
            secret,
            None,
        ),
        (
            "Message livreur",
            "delivery.message_sent",
            {"event": "delivery.message_sent", "house_id": 42, "action": "message_sent", "at": now_iso},
            now,
            secret,
            None,
        ),
        (
            "Signature demandée",
            "signature.requested",
            {"event": "signature.requested", "house_id": 42, "at": now_iso},
            now,
            secret,
            None,
        ),
        (
            "Signature validée",
            "signature.validated",
            {"event": "signature.validated", "house_id": 42, "at": now_iso},
            now,
            secret,
            None,
        ),
        # Cas de rejet attendus
        (
            "REJET attendu : PIN erroné (pin.failed)",
            "pin.failed",
            {"event": "pin.failed", "house_id": 42, "at": now_iso},
            now,
            secret,
            None,
        ),
        (
            "REJET attendu : corps modifié (signature HMAC invalide)",
            "qr.scan_succeeded",
            {"event": "qr.scan_succeeded", "house_id": 42, "at": now_iso},
            now,
            secret,
            "tamper",
        ),
        (
            "REJET attendu : horodatage expiré (> 5 min, anti-rejeu)",
            "qr.scan_succeeded",
            {"event": "qr.scan_succeeded", "house_id": 42, "at": now_iso},
            now - 360,
            secret,
            None,
        ),
    ]

    failures = 0
    print()
    for label, event_name, payload, ts, sig_secret, mode in scenarios:
        raw_body = json.dumps(payload, separators=(",", ":"))
        sig_header = sign_deliveryqr_payload(raw_body, sig_secret, ts)
        headers = {
            const.HEADER_EVENT: event_name,
            const.HEADER_SIGNATURE: sig_header,
        }
        sent_body = raw_body + " " if mode == "tamper" else raw_body
        ok, result = hass.receive_webhook(webhook, const, secret, headers, sent_body, now=now)

        expect_ok = not label.startswith("REJET attendu")
        status_tag = "OK" if ok == expect_ok else "FAIL"
        if status_tag == "FAIL":
            failures += 1
        print(f"[{status_tag}] {label} -> accepted={ok}, detail={result}")

    print("\nÉvénements publiés sur le bus HA (`deliveryqr_event`) :", len(hass.bus_events))
    for idx, (ev_type, ev_data) in enumerate(hass.bus_events, 1):
        print(f"  {idx}. {ev_type} | event={ev_data['event']} | house_id={ev_data['house_id']}")

    hass.set_daily_status("absent")
    hass.set_daily_message("Parti tôt — merci de déposer au portail", const.MAX_CUSTOM_LABEL_LENGTH)
    print("\n[OK] Service simulation: set_daily_status('absent') + set_daily_message(...)")

    print("\nÉtat final des entités HA :", json.dumps(hass.snapshot_entities(), ensure_ascii=False, indent=2))
    if failures:
        print(f"\nÉCHEC : {failures} scénario(s) inattendu(s).")
        return 1

    print("\nSuccès : tous les scénarios de simulation et de sécurité sont conformes.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
