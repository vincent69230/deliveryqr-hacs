"""Select DeliveryQR : modification du statut du jour depuis Home Assistant."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN

STATUS_PRESENT = "present"
STATUS_ABSENT = "absent"
OPTIONS = [STATUS_PRESENT, STATUS_ABSENT]
ABSENT_MARKERS = {"absent", "pas là", "pas la", "absente"}


async def async_setup_entry(hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([DailyStatusSelect(data["api"], data["coordinator"], entry)])


class DailyStatusSelect(CoordinatorEntity, SelectEntity):
    _attr_has_entity_name = True
    _attr_name = "Statut du jour"
    _attr_options = OPTIONS

    def __init__(self, api, coordinator, entry) -> None:
        super().__init__(coordinator)
        self._api = api
        self._attr_unique_id = f"{entry.entry_id}_daily_status_select"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry.entry_id)},
            "name": "DeliveryQR",
            "manufacturer": "DeliveryQR",
        }

    @property
    def current_option(self) -> str:
        payload = self.coordinator.data.get("daily_status") or {}
        code = str(payload.get("code") or "").strip().lower()
        if code == STATUS_PRESENT:
            return STATUS_PRESENT
        if code == STATUS_ABSENT:
            return STATUS_ABSENT

        status = str(payload.get("daily_status") or "").strip().lower()
        if not status or any(m in status for m in ABSENT_MARKERS):
            return STATUS_ABSENT
        return STATUS_PRESENT

    async def async_select_option(self, option: str) -> None:
        if option not in OPTIONS:
            raise ValueError(f"Option invalide: {option}")
        await self._api.async_set_daily_status(option)
        await self.coordinator.async_request_refresh()
