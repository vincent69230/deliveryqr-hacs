"""Intégration DeliveryQR pour Home Assistant (préprod).

Le foyer colle un QR DeliveryQR à son adresse ; le livreur scanne et lit les
consignes sans compte. Cette intégration affiche dans HA le dernier scan et
le statut du jour. Le scan reste un outil d'information : jamais une preuve
de livraison (CGV DeliveryQR).
"""

from __future__ import annotations

import json
from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import DeliveryQrApi, DeliveryQrAuthError, DeliveryQrApiError
from .const import (
    CONF_API_KEY,
    CONF_BASE_URL,
    DEFAULT_BASE_URL,
    DOMAIN,
    HA_BUS_EVENT,
    SCAN_INTERVAL_SECONDS,
)
from .webhook import extract_webhook_event, verify_webhook_signature

PLATFORMS = ["sensor", "binary_sensor", "select"]


async def async_handle_webhook(
    hass: HomeAssistant,
    secret: str,
    headers: dict[str, str],
    raw_body: bytes | str,
) -> tuple[bool, str]:
    """Vérifie un webhook DeliveryQR signé et publie deliveryqr_event sur le bus HA."""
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


async def async_setup(hass: HomeAssistant) -> bool:
    """Service deliveryqr.set_daily_status (scope ha:write requis côté clé)."""

    async def _handle_set_daily_status(call: ServiceCall) -> None:
        status = str(call.data.get("status", "")).strip().lower()
        if status not in ("present", "absent"):
            raise ValueError("status doit être present ou absent")
        for data in hass.data.get(DOMAIN, {}).values():
            await data["api"].async_set_daily_status(status)
            await data["coordinator"].async_request_refresh()

    hass.services.async_register(DOMAIN, "set_daily_status", _handle_set_daily_status)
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
            events = await api.async_get_scan_events(limit=50)
        except DeliveryQrAuthError as err:
            raise UpdateFailed(f"Clé révoquée: {err}") from err
        except DeliveryQrApiError as err:
            raise UpdateFailed(str(err)) from err
        return {"daily_status": status, "events": events.get("events", [])}

    coordinator = DataUpdateCoordinator(
        hass,
        hass.logger.getChild(DOMAIN),
        name=DOMAIN,
        update_method=_update,
        update_interval=timedelta(seconds=SCAN_INTERVAL_SECONDS),
    )
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {"api": api, "coordinator": coordinator}
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
