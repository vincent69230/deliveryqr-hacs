"""Intégration DeliveryQR pour Home Assistant (v0.5.0 — connexion simplifiée par clé unique).

Une seule clé suffit :
- Contrôles bidirectionnels : Statut du jour (Présent / Absent) & Message de consigne.
- Événements livreur : Scan (qr.scan_succeeded) & Colis déposé (delivery.completed),
  fonctionnant automatiquement en local (synchronisation /state) ET en instantané (auto-webhook HTTPS si disponible).
"""

from __future__ import annotations

import json
import logging
from collections.abc import Callable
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
    WEBHOOK_EVENTS,
)
from .webhook import extract_webhook_event, verify_webhook_signature

_LOGGER = logging.getLogger(__name__)
PLATFORMS = ["select", "text", "event"]


async def async_handle_webhook(
    hass: HomeAssistant,
    secret: str,
    headers: dict[str, str],
    raw_body: bytes | str,
    emit_fn: Callable[[dict], None] | None = None,
) -> tuple[bool, str]:
    """Vérifie un webhook DeliveryQR signé (Scan ou Colis OK) et publie l'événement."""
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

    normalized = {**payload, "event": event_name}
    if emit_fn is not None:
        emit_fn(normalized)
    else:
        hass.bus.async_fire(HA_BUS_EVENT, normalized)
    return True, event_name


async def async_setup(hass: HomeAssistant, config: dict | None = None) -> bool:
    """Enregistre les 2 services pilotables : statut et message de consigne."""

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

    entry_state: dict = {
        "api": api,
        "coordinator": None,
        "webhook_id": None,
        "seen_event_ids": set(),
        "event_listeners": [],
        "seeded": False,
    }

    def _emit_event(payload: dict, *, initial_seed: bool = False) -> None:
        event_name = str(payload.get("event") or "").strip()
        if event_name not in WEBHOOK_EVENTS:
            return
        event_id = str(payload.get("event_id") or f"{event_name}:{payload.get('at', '')}").strip()
        if not event_id:
            return
        seen: set[str] = entry_state["seen_event_ids"]
        if initial_seed:
            seen.add(event_id)
            return
        if event_id in seen:
            return
        if len(seen) >= 64:
            seen.clear()
        seen.add(event_id)

        normalized = {**payload, "event": event_name}
        hass.bus.async_fire(HA_BUS_EVENT, normalized)
        for listener in list(entry_state["event_listeners"]):
            listener(event_name, normalized)

    async def _update() -> dict:
        try:
            state = await api.async_get_state()
        except DeliveryQrAuthError as err:
            raise UpdateFailed(f"Clé désactivée: {err}") from err
        except DeliveryQrApiError as err:
            raise UpdateFailed(str(err)) from err

        last_event = state.get("last_event")
        if not entry_state["seeded"]:
            entry_state["seeded"] = True
            if isinstance(last_event, dict):
                _emit_event(last_event, initial_seed=True)
        elif isinstance(last_event, dict):
            _emit_event(last_event, initial_seed=False)

        return state

    coordinator = DataUpdateCoordinator(
        hass,
        _LOGGER,
        name=DOMAIN,
        update_method=_update,
        update_interval=timedelta(seconds=SCAN_INTERVAL_SECONDS),
    )
    entry_state["coordinator"] = coordinator
    await coordinator.async_config_entry_first_refresh()

    webhook_id = str(entry.data.get(CONF_WEBHOOK_ID, "")).strip()
    webhook_secret = str(entry.data.get(CONF_WEBHOOK_SECRET, "")).strip()

    if not (webhook_id and webhook_secret):
        try:
            auto_id = f"deliveryqr_{entry.entry_id.lower()}"
            ext_url = ha_webhook.async_generate_url(
                hass,
                auto_id,
                allow_internal=False,
                allow_ip=False,
            )
            if ext_url.startswith("https://"):
                auto_res = await api.async_register_auto_webhook(ext_url)
                if auto_res and auto_res.get("ok") and auto_res.get("secret"):
                    webhook_id = auto_id
                    webhook_secret = str(auto_res["secret"])
                    _LOGGER.debug("Auto-webhook HTTPS DeliveryQR activé.")
        except Exception:  # noqa: BLE001 - normal sur Home Assistant purement local (sans URL externe)
            _LOGGER.debug("Home Assistant local sans URL HTTPS externe : synchronisation directe active.")

    if webhook_id and webhook_secret:
        async def _webhook_endpoint(hass_obj: HomeAssistant, wh_id: str, request: web.Request) -> web.Response:
            raw_body = await request.read()
            headers = dict(request.headers)
            ok, detail = await async_handle_webhook(
                hass_obj,
                webhook_secret,
                headers,
                raw_body,
                emit_fn=lambda payload: _emit_event(payload, initial_seed=False),
            )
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
        entry_state["webhook_id"] = webhook_id

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = entry_state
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
