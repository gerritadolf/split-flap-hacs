"""Shared entity helpers for Split-Flap integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import SplitFlapDataUpdateCoordinator


class SplitFlapEntity(CoordinatorEntity[SplitFlapDataUpdateCoordinator]):
    """Base Split-Flap entity."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: SplitFlapDataUpdateCoordinator, entry: ConfigEntry) -> None:
        super().__init__(coordinator)
        self._entry = entry

    @property
    def device_info(self) -> DeviceInfo:
        """Return device info."""
        host = self._entry.data.get("host", "split-flap")
        version = None
        if self.coordinator.data:
            version = self.coordinator.data.get("version")

        return DeviceInfo(
            identifiers={(DOMAIN, self._entry.entry_id)},
            name=f"Split-Flap ({host})",
            manufacturer="Split-Flap Project",
            model="ESP01 Split-Flap Hub",
            sw_version=version,
            configuration_url=f"http://{host}:{self._entry.data.get('port', 80)}",
        )
