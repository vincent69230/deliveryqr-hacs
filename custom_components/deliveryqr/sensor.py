"""Capteurs DeliveryQR : dernier scan, compteurs jour/7j/30j."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN


async def async_setup_entry(hass: HomeAssistant, entry, async_add_entities: AddEntitiesCallback) -> None:
    data = hass.data[DOMAIN][entry.entry_id]
    coordinator = data["coordinator"]
    async_add_entities([
        LastScanSensor(coordinator, entry),
        ScanCountSensor(coordinator, entry, "day", 1),
        ScanCountSensor(coordinator, entry, "week", 7),
        ScanCountSensor(coordinator, entry, "month", 30),
    ])


class _Base(CoordinatorEntity):
    _attr_has_entity_name = True

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_{self._key}"
        self._attr_device_info = {"identifiers": {(DOMAIN, entry.entry_id)}}


class LastScanSensor(_Base, SensorEntity):
    _key = "last_scan"
    _attr_name = "Dernier scan"

    @property
    def native_value(self):
        events = self.coordinator.data.get("events", [])
        return events[0]["at"] if events else None


class ScanCountSensor(_Base, SensorEntity):
    def __init__(self, coordinator, entry, period: str, days: int) -> None:
        self._period = period
        self._days = days
        self._key = f"scans_{period}"
        super().__init__(coordinator, entry)
        self._attr_name = f"Scans {period} ({days} j)"

    @property
    def native_value(self) -> int:
        cutoff = datetime.now(timezone.utc) - timedelta(days=self._days)
        count = 0
        for ev in self.coordinator.data.get("events", []):
            try:
                if datetime.fromisoformat(ev["at"]) >= cutoff:
                    count += 1
            except ValueError:
                continue
        return count
