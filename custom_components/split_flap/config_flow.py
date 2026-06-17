"""Config flow for Split-Flap integration."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_HOST
from homeassistant.data_entry_flow import FlowResult

from .api import SplitFlapApiClient, SplitFlapApiError
from .const import CONF_PORT, DEFAULT_PORT, DOMAIN


class SplitFlapConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Split-Flap."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = int(user_input[CONF_PORT])

            await self.async_set_unique_id(f"{host}:{port}")
            self._abort_if_unique_id_configured()

            api = SplitFlapApiClient(self.hass, host, port)

            try:
                health_ok = await api.async_health()
                settings = await api.async_get_settings()
            except SplitFlapApiError:
                errors["base"] = "cannot_connect"
            else:
                if not health_ok:
                    errors["base"] = "cannot_connect"
                elif not self._valid_settings_payload(settings):
                    errors["base"] = "invalid_settings"
                else:
                    title = f"Split-Flap ({host})"
                    return self.async_create_entry(
                        title=title,
                        data={CONF_HOST: host, CONF_PORT: port},
                    )

        schema = vol.Schema(
            {
                vol.Required(CONF_HOST): str,
                vol.Required(CONF_PORT, default=DEFAULT_PORT): vol.All(vol.Coerce(int), vol.Range(min=1, max=65535)),
            }
        )

        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    @staticmethod
    def _valid_settings_payload(payload: dict[str, Any]) -> bool:
        required_keys = ("alignment", "flapSpeed", "deviceMode", "unitCount")
        return all(key in payload for key in required_keys)
