"""Entité Text DeliveryQR : modification du message de consigne depuis Home Assistant."""

from __future__ import annotations

from homeassistant.components.text import TextEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MAX_CONSIGNE_LENGTH


async def async_setup_entry(hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([ConsigneMessageText(data["api"], data["coordinator"], entry)])


class ConsigneMessageText(CoordinatorEntity, TextEntity):
    """Message de consigne (max 200 caractères) visible par le livreur au scan."""

    _attr_has_entity_name = True
    _attr_name = "Message de consigne"
    _attr_native_min = 0
    _attr_native_max = MAX_CONSIGNE_LENGTH

    def __init__(self, api, coordinator, entry) -> None:
        super().__init__(coordinator)
        self._api = api
        self._attr_unique_id = f"{entry.entry_id}_consigne_message_text"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "DeliveryQR",
            "manufacturer": "DeliveryQR",
        }

    @property
    def native_value(self) -> str:
        consigne = self.coordinator.data.get("consigne") or {}
        return str(consigne.get("message") or "")[:MAX_CONSIGNE_LENGTH]

    async def async_set_value(self, value: str) -> None:
        await self._api.async_set_consigne(value)
        await self.coordinator.async_request_refresh()
