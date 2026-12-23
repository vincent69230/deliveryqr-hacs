"""Tests unitaires stdlib pour DeliveryQR HACS v0.5.0 (connexion simplifiée par clé unique)."""

from __future__ import annotations

import ast
import hashlib
import hmac
import importlib.util
import json
import sys
import types
import unittest
from pathlib import Path

COMPONENT_DIR = Path(__file__).resolve().parents[1] / "custom_components" / "deliveryqr"

# Charge const.py et webhook.py sans dépendance Home Assistant.
_pkg = types.ModuleType("deliveryqr")
_pkg.__path__ = [str(COMPONENT_DIR)]
sys.modules.setdefault("deliveryqr", _pkg)

_const_spec = importlib.util.spec_from_file_location("deliveryqr.const", COMPONENT_DIR / "const.py")
assert _const_spec and _const_spec.loader
const = importlib.util.module_from_spec(_const_spec)
sys.modules["deliveryqr.const"] = const
_const_spec.loader.exec_module(const)

_wh_spec = importlib.util.spec_from_file_location("deliveryqr.webhook", COMPONENT_DIR / "webhook.py")
assert _wh_spec and _wh_spec.loader
webhook = importlib.util.module_from_spec(_wh_spec)
sys.modules["deliveryqr.webhook"] = webhook
_wh_spec.loader.exec_module(webhook)


def _sign(body: str, secret: str, ts: int) -> str:
    digest = hmac.new(secret.encode("utf-8"), f"{ts}.{body}".encode("utf-8"), hashlib.sha256).hexdigest()
    return f"t={ts},v1={digest}"


class WebhookAndSingleKeyScopeTest(unittest.TestCase):
    def test_strict_two_events_scope(self) -> None:
        self.assertEqual(const.WEBHOOK_EVENTS, ("qr.scan_succeeded", "delivery.completed"))
        self.assertEqual(const.MAX_CONSIGNE_LENGTH, 200)
        self.assertEqual(const.SCAN_INTERVAL_SECONDS, 15)

    def test_single_key_config_flow_and_clean_platforms(self) -> None:
        self.assertFalse((COMPONENT_DIR / "sensor.py").exists())
        self.assertFalse((COMPONENT_DIR / "binary_sensor.py").exists())
        self.assertTrue((COMPONENT_DIR / "select.py").exists())
        self.assertTrue((COMPONENT_DIR / "text.py").exists())
        self.assertTrue((COMPONENT_DIR / "event.py").exists())

        manifest = json.loads((COMPONENT_DIR / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["version"], "0.5.1")

        # Vérifie que le formulaire de connexion ne demande qu'un seul champ : api_key.
        strings = json.loads((COMPONENT_DIR / "strings.json").read_text(encoding="utf-8"))
        fr = json.loads((COMPONENT_DIR / "translations" / "fr.json").read_text(encoding="utf-8"))
        en = json.loads((COMPONENT_DIR / "translations" / "en.json").read_text(encoding="utf-8"))
        for lang_data in (strings, fr, en):
            self.assertEqual(list(lang_data["config"]["step"]["user"]["data"].keys()), ["api_key"])

        services = (COMPONENT_DIR / "services.yaml").read_text(encoding="utf-8")
        self.assertIn("set_daily_status:", services)
        self.assertIn("set_consigne_message:", services)

        init_tree = ast.parse((COMPONENT_DIR / "__init__.py").read_text(encoding="utf-8"))
        platforms = None
        for node in init_tree.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == "PLATFORMS":
                        platforms = ast.literal_eval(node.value)
        self.assertEqual(platforms, ["select", "text", "event"])

    def test_valid_primary_and_legacy_headers(self) -> None:
        secret = "super-secret"
        body = '{"event":"qr.scan_succeeded","house_id":1}'
        ts = 1_700_000_000
        sig = _sign(body, secret, ts)

        self.assertEqual(
            webhook.verify_webhook_signature({const.HEADER_SIGNATURE: sig}, body, secret, now=ts + 10),
            (True, "ok"),
        )
        self.assertEqual(
            webhook.verify_webhook_signature(
                {const.LEGACY_HEADER_SIGNATURE.lower(): sig},
                body.encode("utf-8"),
                secret,
                now=ts - 10,
            ),
            (True, "ok"),
        )

    def test_rejects_wrong_secret_tampered_body_and_malformed(self) -> None:
        secret = "super-secret"
        body = '{"event":"delivery.completed"}'
        ts = 1_700_000_000
        sig = _sign(body, secret, ts)

        self.assertEqual(
            webhook.verify_webhook_signature({const.HEADER_SIGNATURE: sig}, body, "wrong-secret", now=ts),
            (False, "invalid_signature"),
        )
        self.assertEqual(
            webhook.verify_webhook_signature({const.HEADER_SIGNATURE: sig}, body + " ", secret, now=ts),
            (False, "invalid_signature"),
        )
        self.assertEqual(
            webhook.verify_webhook_signature({const.HEADER_SIGNATURE: "bad-header"}, body, secret, now=ts),
            (False, "malformed_signature"),
        )
        self.assertEqual(
            webhook.verify_webhook_signature({}, body, secret, now=ts),
            (False, "missing_signature"),
        )
        self.assertEqual(
            webhook.verify_webhook_signature({const.HEADER_SIGNATURE: sig}, body, "", now=ts),
            (False, "missing_secret"),
        )

    def test_rejects_replayed_or_future_timestamp(self) -> None:
        secret = "super-secret"
        body = '{"event":"delivery.completed"}'
        ts = 1_700_000_000
        sig = _sign(body, secret, ts)

        self.assertEqual(
            webhook.verify_webhook_signature({const.HEADER_SIGNATURE: sig}, body, secret, now=ts + 301),
            (False, "timestamp_out_of_range"),
        )
        self.assertEqual(
            webhook.verify_webhook_signature({const.HEADER_SIGNATURE: sig}, body, secret, now=ts - 301),
            (False, "timestamp_out_of_range"),
        )

    def test_extract_webhook_event_accepts_only_scan_and_colis_ok(self) -> None:
        for ev in ("qr.scan_succeeded", "delivery.completed"):
            self.assertEqual(webhook.extract_webhook_event({const.HEADER_EVENT: ev}, {}), ev)
            self.assertEqual(webhook.extract_webhook_event({const.LEGACY_HEADER_EVENT: ev}, {}), ev)
            self.assertEqual(webhook.extract_webhook_event({}, {"event": ev}), ev)

        for removed in (
            "delivery.message_sent",
            "signature.requested",
            "signature.validated",
            "pin.failed",
            "unknown.event",
        ):
            self.assertIsNone(webhook.extract_webhook_event({const.HEADER_EVENT: removed}, {}))
            self.assertIsNone(webhook.extract_webhook_event({}, {"event": removed}))

        self.assertIsNone(webhook.extract_webhook_event({}, {}))


if __name__ == "__main__":
    unittest.main()
