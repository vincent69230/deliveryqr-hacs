"""Intégration DeliveryQR pour Home Assistant (v0.4.0 — périmètre épuré).

- Événements envoyés par DeliveryQR vers HA : Scan (qr.scan_succeeded) et Colis OK (delivery.completed).
- Actions pilotables depuis HA vers DeliveryQR : modification du statut et modification du message de consigne.
"""

from __future__ import annotations

import json
import logging
from datetime import timedelta

from aiohttp import web
from homeassistant.components import webhook as ha_webhook
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import DeliveryQrApi, DeliveryQrApiError, DeliveryQrAuthError
from .const import (
    CONF_API_KEY,
    CONF_BASE_URL,
    CONF_WEBHOOK_ID,
    CONF_WEBHOOK_SECRET,
    DEFAULT_BASE_URL,
    DOMAIN,
    HA_BUS_EVENT,
    MAX_CONSIGNE_LENGTH,
    SCAN_INTERVAL_SECONDS,
)
from .webhook import extract_webhook_event, verify_webhook_signature

_LOGGER = logging.getLogger(__name__)
PLATFORMS = ["select", "text"]


async def async_handle_webhook(
    hass: HomeAssistant,
    secret: str,
    headers: dict[str, str],
    raw_body: bytes | str,
) -> tuple[bool, str]:
    """Vérifie un webhook DeliveryQR signé (Scan ou Colis OK) et publie deliveryqr_event sur le bus HA."""
    ok, reason = verify_webhook_signature(headers, raw_body, secret)
    if not ok:
        return False, reason

    text = raw_body.decode("utf-8") if isinstance(raw_body, bytes) else raw_body
    try:
        payload = json.loads(text)
    except ValueError:
        return False, "invalid_json"

    if not isinstance(payload, dict):
        return False, "invalid_payload"

    event_name = extract_webhook_event(headers, payload)
    if event_name is None:
        return False, "unknown_event"

    hass.bus.async_fire(HA_BUS_EVENT, {**payload, "event": event_name})
    return True, event_name


async def async_setup(hass: HomeAssistant, config: dict | None = None) -> bool:
    """Enregistre uniquement les 2 services pilotables : statut et message de consigne."""

    async def _handle_set_daily_status(call: ServiceCall) -> None:
        status = str(call.data.get("status", "")).strip().lower()
        if status not in ("present", "absent"):
            raise ValueError("status doit être present ou absent")
        for data in hass.data.get(DOMAIN, {}).values():
            await data["api"].async_set_daily_status(status)
            await data["coordinator"].async_request_refresh()

    async def _handle_set_consigne_message(call: ServiceCall) -> None:
        if "message" not in call.data:
            raise ValueError("message requis")
        message = str(call.data.get("message") or "")[:MAX_CONSIGNE_LENGTH]
        for data in hass.data.get(DOMAIN, {}).values():
            await data["api"].async_set_consigne(message)
            await data["coordinator"].async_request_refresh()

    hass.services.async_register(DOMAIN, "set_daily_status", _handle_set_daily_status)
    hass.services.async_register(DOMAIN, "set_consigne_message", _handle_set_consigne_message)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    api = DeliveryQrApi(
        entry.data[CONF_API_KEY],
        entry.data.get(CONF_BASE_URL, DEFAULT_BASE_URL),
        async_get_clientsession(hass),
    )

    async def _update() -> dict:
        try:
            status = await api.async_get_daily_status()
            consigne = await api.async_get_consigne()
        except DeliveryQrAuthError as err:
            raise UpdateFailed(f"Jeton révoqué: {err}") from err
        except DeliveryQrApiError as err:
            raise UpdateFailed(str(err)) from err
        return {"daily_status": status, "consigne": consigne}

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=DOMAIN,
        update_method=_update,
        update_interval=timedelta(seconds=SCAN_INTERVAL_SECONDS),
    )
    await coordinator.async_config_entry_first_refresh()

    webhook_id = str(entry.data.get(CONF_WEBHOOK_ID, "")).strip()
    webhook_secret = str(entry.data.get(CONF_WEBHOOK_SECRET, "")).strip()
    if webhook_id and webhook_secret:
        async def _webhook_endpoint(hass_obj: HomeAssistant, wh_id: str, request: web.Request) -> web.Response:
            raw_body = await request.read()
            headers = dict(request.headers)
            ok, detail = await async_handle_webhook(hass_obj, webhook_secret, headers, raw_body)
            if not ok:
                _LOGGER.warning("Webhook DeliveryQR refusé (%s)", detail)
                code = 401 if detail in ("missing_signature", "malformed_signature", "invalid_signature", "timestamp_out_of_range") else 400
                return web.json_response({"ok": False, "error": detail}, status=code)
            await coordinator.async_request_refresh()
            return web.json_response({"ok": True, "event": detail})

        ha_webhook.async_register(
            hass,
            DOMAIN,
            "DeliveryQR",
            webhook_id,
            _webhook_endpoint,
            allowed_methods=["POST"],
        )

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "api": api,
        "coordinator": coordinator,
        "webhook_id": webhook_id if webhook_id and webhook_secret else None,
    }
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    if entry_data and entry_data.get("webhook_id"):
        ha_webhook.async_unregister(hass, entry_data["webhook_id"])

    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok and DOMAIN in hass.data:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok
