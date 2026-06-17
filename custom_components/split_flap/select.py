"""Select entities for Split-Flap."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    ALIGN_CENTER,
    ALIGN_LEFT,
    ALIGN_RIGHT,
    ATTR_ALIGNMENT,
    ATTR_DEVICE_MODE,
    MODE_CLOCK,
    MODE_COUNTDOWN,
    MODE_DATE,
    MODE_TEXT,
)
from .entity import SplitFlapEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Split-Flap select entities."""
    coordinator = hass.data["split_flap"][entry.entry_id]["coordinator"]
    async_add_entities(
        [
            SplitFlapModeSelect(coordinator, entry),
            SplitFlapAlignmentSelect(coordinator, entry),
        ]
    )


class SplitFlapModeSelect(SplitFlapEntity, SelectEntity):
    """Device mode selector."""

    _attr_name = "Mode"
    _attr_options = [MODE_TEXT, MODE_CLOCK, MODE_DATE, MODE_COUNTDOWN]

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_mode"

    @property
    def current_option(self) -> str | None:
        if not self.coordinator.data:
            return None
        return self.coordinator.data.get(ATTR_DEVICE_MODE)

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_set_mode(option)


class SplitFlapAlignmentSelect(SplitFlapEntity, SelectEntity):
    """Text alignment selector."""

    _attr_name = "Alignment"
    _attr_options = [ALIGN_LEFT, ALIGN_CENTER, ALIGN_RIGHT]

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_alignment"

    @property
    def current_option(self) -> str | None:
        if not self.coordinator.data:
            return None
        return self.coordinator.data.get(ATTR_ALIGNMENT)

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_set_alignment(option)
