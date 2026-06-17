"""Text entities for Split-Flap."""

from __future__ import annotations

from homeassistant.components.text import TextEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .entity import SplitFlapEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Split-Flap text entities."""
    coordinator = hass.data["split_flap"][entry.entry_id]["coordinator"]
    async_add_entities([SplitFlapMessageText(coordinator, entry)])


class SplitFlapMessageText(SplitFlapEntity, TextEntity):
    """Text input entity for message updates."""

    _attr_name = "Message"
    _attr_native_max = 75

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_message"
        self._native_value = ""

    @property
    def native_value(self) -> str | None:
        if self.coordinator.data:
            return self.coordinator.desired.input_text
        return self._native_value

    async def async_set_value(self, value: str) -> None:
        self._native_value = value
        await self.coordinator.async_set_text(value)
