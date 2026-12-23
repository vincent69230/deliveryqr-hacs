"""Entité Event DeliveryQR : détection visuelle dans Home Assistant (Scan & Colis déposé)."""

from __future__ import annotations

from homeassistant.components.event import EventEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN

EVENT_TYPE_MAP = {
    "qr.scan_succeeded": "scan",
    "delivery.completed": "colis_ok",
}


async def async_setup_entry(hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    entity = DeliveryQrCourierEvent(entry, data)
    async_add_entities([entity])


class DeliveryQrCourierEvent(EventEntity):
    """Événement natif Home Assistant déclenché au scan du livreur et au dépôt confirmé."""

    _attr_has_entity_name = True
    _attr_name = "Passage livreur"
    _attr_event_types = ["scan", "colis_ok"]

    def __init__(self, entry, entry_data: dict) -> None:
        self._entry_data = entry_data
        self._attr_unique_id = f"{entry.entry_id}_courier_event"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "DeliveryQR",
            "manufacturer": "DeliveryQR",
        }
        self._unsub = None

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()

        @callback
        def _on_deliveryqr_event(event_name: str, payload: dict) -> None:
            mapped = EVENT_TYPE_MAP.get(event_name)
            if mapped is None:
                return
            self._trigger_event(
                mapped,
                {
                    "event": event_name,
                    "at": payload.get("at"),
                    "test": bool(payload.get("test", False)),
                },
            )
            self.async_write_ha_state()

        self._entry_data["event_listeners"].append(_on_deliveryqr_event)
        self._unsub = _on_deliveryqr_event

    async def async_will_remove_from_hass(self) -> None:
        if self._unsub in self._entry_data.get("event_listeners", []):
            self._entry_data["event_listeners"].remove(self._unsub)
        await super().async_will_remove_from_hass()
