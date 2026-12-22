"""Entité Text DeliveryQR : message court du jour affiché au livreur (scope ha:write)."""

from __future__ import annotations

from homeassistant.components.text import TextEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MAX_CUSTOM_LABEL_LENGTH


async def async_setup_entry(hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([DailyMessageText(data["api"], data["coordinator"], entry)])


class DailyMessageText(CoordinatorEntity, TextEntity):
    """Message personnalisé court (max 60 caractères) visible au scan du QR code."""

    _attr_has_entity_name = True
    _attr_name = "Message du jour"
    _attr_native_min = 0
    _attr_native_max = MAX_CUSTOM_LABEL_LENGTH

    def __init__(self, api, coordinator, entry) -> None:
        super().__init__(coordinator)
        self._api = api
        self._attr_unique_id = f"{entry.entry_id}_daily_message"
        self._attr_device_info = {"identifiers": {(DOMAIN, entry.entry_id)}}

    @property
    def native_value(self) -> str:
        return ((self.coordinator.data.get("daily_status") or {}).get("custom_label") or "")

    async def async_set_value(self, value: str) -> None:
        cleaned = value.strip()[:MAX_CUSTOM_LABEL_LENGTH]
        await self._api.async_set_daily_message(cleaned)
        await self.coordinator.async_request_refresh()
