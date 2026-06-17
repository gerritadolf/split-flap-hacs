"""Number entities for Split-Flap."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import ATTR_FLAP_SPEED
from .entity import SplitFlapEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Split-Flap number entities."""
    coordinator = hass.data["split_flap"][entry.entry_id]["coordinator"]
    async_add_entities([SplitFlapSpeedNumber(coordinator, entry)])


class SplitFlapSpeedNumber(SplitFlapEntity, NumberEntity):
    """Flap speed percentage."""

    _attr_name = "Flap Speed"
    _attr_native_min_value = 1
    _attr_native_max_value = 100
    _attr_native_step = 1
    _attr_native_unit_of_measurement = "%"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_flap_speed"

    @property
    def native_value(self) -> float | None:
        if not self.coordinator.data:
            return None
        try:
            return float(self.coordinator.data.get(ATTR_FLAP_SPEED))
        except (TypeError, ValueError):
            return None

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.async_set_speed(int(value))
