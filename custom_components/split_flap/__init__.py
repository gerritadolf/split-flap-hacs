"""Split-Flap integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant

from .api import SplitFlapApiClient
from .const import CONF_PORT, DEFAULT_SCAN_INTERVAL, DOMAIN
from .coordinator import SplitFlapDataUpdateCoordinator

PLATFORMS = ["select", "number", "text", "datetime", "button", "sensor"]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Split-Flap from a config entry."""
    host = entry.data[CONF_HOST]
    port = entry.data[CONF_PORT]

    api = SplitFlapApiClient(hass, host, port)
    coordinator = SplitFlapDataUpdateCoordinator(
        hass,
        api,
        scan_interval_seconds=DEFAULT_SCAN_INTERVAL,
    )

    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "api": api,
        "coordinator": coordinator,
    }

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id, None)
    return unload_ok
