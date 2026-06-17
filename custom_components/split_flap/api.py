"""HTTP API client for Split-Flap devices."""

from __future__ import annotations

from typing import Any

from aiohttp import ClientError

from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession


class SplitFlapApiError(Exception):
    """Raised when Split-Flap API calls fail."""


class SplitFlapApiClient:
    """Small API client for the Split-Flap firmware endpoints."""

    def __init__(self, hass: HomeAssistant, host: str, port: int) -> None:
        self._hass = hass
        self._host = host
        self._port = port

    @property
    def host(self) -> str:
        """Return configured host."""
        return self._host

    @property
    def base_url(self) -> str:
        """Return base URL for requests."""
        return f"http://{self._host}:{self._port}"

    async def _async_request(
        self,
        method: str,
        path: str,
        **kwargs: Any,
    ):
        session = async_get_clientsession(self._hass)
        url = f"{self.base_url}{path}"

        try:
            response = await session.request(method, url, **kwargs)
            return response
        except ClientError as err:
            raise SplitFlapApiError(f"Request failed for {path}: {err}") from err

    async def async_health(self) -> bool:
        """Check health endpoint."""
        response = await self._async_request("GET", "/health")
        text = await response.text()

        return response.status == 200 and text.strip().lower() == "healthy"

    async def async_get_settings(self) -> dict[str, Any]:
        """Read current settings from device."""
        response = await self._async_request("GET", "/settings")
        if response.status != 200:
            raise SplitFlapApiError(f"Unexpected /settings status: {response.status}")

        try:
            payload = await response.json(content_type=None)
        except ValueError as err:
            raise SplitFlapApiError("Invalid JSON from /settings") from err

        if not isinstance(payload, dict):
            raise SplitFlapApiError("Unexpected /settings payload type")

        return payload

    async def async_submit_form(
        self,
        *,
        alignment: str,
        flap_speed: int,
        device_mode: str,
        input_text: str,
        countdown_unix: int,
    ) -> None:
        """Submit the core form payload to POST /."""
        form_data = {
            "alignment": alignment,
            "flapSpeed": str(flap_speed),
            "deviceMode": device_mode,
            "inputText": input_text,
            "scheduledDateTimeUnix": "0",
            "countdownDateTimeUnix": str(countdown_unix),
        }

        response = await self._async_request(
            "POST",
            "/",
            data=form_data,
            allow_redirects=False,
        )

        if response.status not in (200, 302, 303):
            raise SplitFlapApiError(f"Unexpected POST / status: {response.status}")

    async def async_reboot(self) -> None:
        """Request device reboot."""
        response = await self._async_request("GET", "/reboot")
        if response.status != 200:
            raise SplitFlapApiError(f"Unexpected /reboot status: {response.status}")

    async def async_reset_units(self) -> None:
        """Request unit reset/calibration."""
        response = await self._async_request("GET", "/reset-units", allow_redirects=False)
        if response.status not in (200, 302, 303):
            raise SplitFlapApiError(f"Unexpected /reset-units status: {response.status}")

    async def async_ota(self) -> None:
        """Request OTA mode."""
        response = await self._async_request("GET", "/ota")
        if response.status != 200:
            raise SplitFlapApiError(f"Unexpected /ota status: {response.status}")

    async def async_reset_wifi(self) -> None:
        """Request WiFi settings reset."""
        response = await self._async_request("GET", "/reset-wifi")
        if response.status != 200:
            raise SplitFlapApiError(f"Unexpected /reset-wifi status: {response.status}")
