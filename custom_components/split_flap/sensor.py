"""Sensor entities for Split-Flap."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import ATTR_LAST_MESSAGE_RECEIVED, ATTR_UNIT_COUNT, ATTR_VERSION
from .entity import SplitFlapEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Split-Flap sensors."""
    coordinator = hass.data["split_flap"][entry.entry_id]["coordinator"]
    async_add_entities(
        [
            SplitFlapVersionSensor(coordinator, entry),
            SplitFlapUnitCountSensor(coordinator, entry),
            SplitFlapLastReceivedSensor(coordinator, entry),
        ]
    )


class SplitFlapVersionSensor(SplitFlapEntity, SensorEntity):
    """Firmware version sensor."""

    _attr_name = "Version"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_version"

    @property
    def native_value(self) -> str | None:
        if not self.coordinator.data:
            return None
        return self.coordinator.data.get(ATTR_VERSION)


class SplitFlapUnitCountSensor(SplitFlapEntity, SensorEntity):
    """Unit count sensor."""

    _attr_name = "Unit Count"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_unit_count"

    @property
    def native_value(self) -> int | None:
        if not self.coordinator.data:
            return None
        try:
            return int(self.coordinator.data.get(ATTR_UNIT_COUNT))
        except (TypeError, ValueError):
            return None


class SplitFlapLastReceivedSensor(SplitFlapEntity, SensorEntity):
    """Last received message timestamp text from device."""

    _attr_name = "Last Message Received"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_last_received"

    @property
    def native_value(self) -> str | None:
        if not self.coordinator.data:
            return None
        value = self.coordinator.data.get(ATTR_LAST_MESSAGE_RECEIVED)
        if value in (None, ""):
            return "N/A"
        return str(value)
