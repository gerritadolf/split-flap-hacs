"""Datetime entities for Split-Flap."""

from __future__ import annotations

from datetime import UTC, datetime

from homeassistant.components.datetime import DateTimeEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import ATTR_COUNTDOWN_UNIX
from .entity import SplitFlapEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Split-Flap datetime entities."""
    coordinator = hass.data["split_flap"][entry.entry_id]["coordinator"]
    async_add_entities([SplitFlapCountdownDateTime(coordinator, entry)])


class SplitFlapCountdownDateTime(SplitFlapEntity, DateTimeEntity):
    """Countdown target datetime."""

    _attr_name = "Countdown Target"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_countdown"

    @property
    def native_value(self) -> datetime | None:
        if not self.coordinator.data:
            return None

        try:
            countdown_unix = int(self.coordinator.data.get(ATTR_COUNTDOWN_UNIX, 0))
        except (TypeError, ValueError):
            return None

        if countdown_unix <= 0:
            return None

        return datetime.fromtimestamp(countdown_unix, tz=UTC)

    async def async_set_value(self, value: datetime) -> None:
        await self.coordinator.async_set_countdown_datetime(value)
