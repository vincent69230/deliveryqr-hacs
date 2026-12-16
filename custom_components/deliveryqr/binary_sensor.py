"""Binary sensor DeliveryQR : statut du jour (présent/absent)."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorEntity
from datetime import datetime, timedelta, timezone

from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN

ABSENT_MARKERS = {"absent", "pas là", "pas la", "absente"}


async def async_setup_entry(hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([DailyStatusBinarySensor(data["coordinator"], entry), ScanRecentBinarySensor(data["coordinator"], entry)])


class DailyStatusBinarySensor(CoordinatorEntity, BinarySensorEntity):
    _attr_has_entity_name = True
    _attr_name = "Statut du jour (présent)"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_daily_status"
        self._attr_device_info = {"identifiers": {(DOMAIN, entry.entry_id)}}

    @property
    def is_on(self) -> bool:
        status = (self.coordinator.data.get("daily_status") or {}).get("daily_status") or ""
        return status.strip() != "" and not any(m in status.lower() for m in ABSENT_MARKERS)


class ScanRecentBinarySensor(CoordinatorEntity, BinarySensorEntity):
    """ON quand un scan a eu lieu il y a moins de 10 minutes (automatisation livreur arrivé)."""

    _attr_has_entity_name = True
    _attr_name = "Scan récent (< 10 min)"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_scan_recent"
        self._attr_device_info = {"identifiers": {(DOMAIN, entry.entry_id)}}

    @property
    def is_on(self) -> bool:
        events = self.coordinator.data.get("events", [])
        if not events:
            return False
        try:
            last = datetime.fromisoformat(events[0]["at"])
        except (ValueError, KeyError, IndexError):
            return False
        if last.tzinfo is None:
            last = last.replace(tzinfo=timezone.utc)
        return datetime.now(timezone.utc) - last < timedelta(minutes=10)
