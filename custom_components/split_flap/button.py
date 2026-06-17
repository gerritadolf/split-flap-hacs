"""Button entities for Split-Flap actions."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import ATTR_OTA_ENABLED, ATTR_WIFI_SETTINGS_RESETTABLE
from .entity import SplitFlapEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Split-Flap button entities."""
    coordinator = hass.data["split_flap"][entry.entry_id]["coordinator"]

    entities: list[ButtonEntity] = [
        SplitFlapRebootButton(coordinator, entry),
        SplitFlapResetUnitsButton(coordinator, entry),
    ]

    if coordinator.data and coordinator.data.get(ATTR_OTA_ENABLED):
        entities.append(SplitFlapOtaButton(coordinator, entry))

    if coordinator.data and coordinator.data.get(ATTR_WIFI_SETTINGS_RESETTABLE):
        entities.append(SplitFlapResetWifiButton(coordinator, entry))

    async_add_entities(entities)


class SplitFlapActionButton(SplitFlapEntity, ButtonEntity):
    """Base button entity class."""


class SplitFlapRebootButton(SplitFlapActionButton):
    """Reboot action."""

    _attr_name = "Reboot"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_reboot"

    async def async_press(self) -> None:
        await self.coordinator.api.async_reboot()


class SplitFlapResetUnitsButton(SplitFlapActionButton):
    """Reset units action."""

    _attr_name = "Reset Unit Calibration"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_reset_units"

    async def async_press(self) -> None:
        await self.coordinator.api.async_reset_units()


class SplitFlapOtaButton(SplitFlapActionButton):
    """OTA action."""

    _attr_name = "OTA Mode"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_ota"

    async def async_press(self) -> None:
        await self.coordinator.api.async_ota()


class SplitFlapResetWifiButton(SplitFlapActionButton):
    """WiFi reset action."""

    _attr_name = "Reset WiFi"

    def __init__(self, coordinator, entry) -> None:
        super().__init__(coordinator, entry)
        self._attr_unique_id = f"{entry.entry_id}_reset_wifi"

    async def async_press(self) -> None:
        await self.coordinator.api.async_reset_wifi()
