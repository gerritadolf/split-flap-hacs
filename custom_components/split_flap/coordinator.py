"""Coordinator for Split-Flap state and writes."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from datetime import datetime, timezone
import logging
from typing import Any

from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import SplitFlapApiClient, SplitFlapApiError
from .const import (
    ATTR_ALIGNMENT,
    ATTR_COUNTDOWN_UNIX,
    ATTR_DEVICE_MODE,
    ATTR_FLAP_SPEED,
    ATTR_TIMEZONE_OFFSET,
    MODE_COUNTDOWN,
    MODE_TEXT,
)


@dataclass(slots=True)
class SplitFlapDesiredState:
    """Desired core state to submit on each update."""

    alignment: str
    flap_speed: int
    device_mode: str
    input_text: str
    countdown_unix: int


class SplitFlapDataUpdateCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Manage updates and commands for a Split-Flap device."""

    def __init__(
        self,
        hass,
        api: SplitFlapApiClient,
        *,
        scan_interval_seconds: int,
    ) -> None:
        logger = logging.getLogger(__name__)
        super().__init__(
            hass,
            logger=logger,
            name="split_flap",
            update_interval=None
            if scan_interval_seconds <= 0
            else timedelta(seconds=scan_interval_seconds),
        )
        self.api = api
        self.desired = SplitFlapDesiredState(
            alignment="left",
            flap_speed=80,
            device_mode=MODE_TEXT,
            input_text="",
            countdown_unix=0,
        )

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            settings = await self.api.async_get_settings()
        except SplitFlapApiError as err:
            raise UpdateFailed(str(err)) from err

        self._sync_desired_from_settings(settings)
        return settings

    def _sync_desired_from_settings(self, settings: dict[str, Any]) -> None:
        self.desired.alignment = str(settings.get(ATTR_ALIGNMENT, self.desired.alignment))
        try:
            self.desired.flap_speed = int(settings.get(ATTR_FLAP_SPEED, self.desired.flap_speed))
        except (TypeError, ValueError):
            pass

        self.desired.device_mode = str(settings.get(ATTR_DEVICE_MODE, self.desired.device_mode))
        self.desired.input_text = str(settings.get("lastWrittenText", self.desired.input_text))
        try:
            self.desired.countdown_unix = int(settings.get(ATTR_COUNTDOWN_UNIX, self.desired.countdown_unix))
        except (TypeError, ValueError):
            pass

    async def async_submit_desired(self) -> None:
        """Submit current desired state to device and refresh."""
        mapped_text = self.desired.input_text
        mapped_text = mapped_text.replace("ä", "$").replace("Ä", "$")
        mapped_text = mapped_text.replace("ö", "&").replace("Ö", "&")
        mapped_text = mapped_text.replace("ü", "#").replace("Ü", "#")

        await self.api.async_submit_form(
            alignment=self.desired.alignment,
            flap_speed=self.desired.flap_speed,
            device_mode=self.desired.device_mode,
            input_text=mapped_text,
            countdown_unix=self.desired.countdown_unix,
        )

        await self.async_request_refresh()

    async def async_set_mode(self, mode: str) -> None:
        self.desired.device_mode = mode
        await self.async_submit_desired()

    async def async_set_alignment(self, alignment: str) -> None:
        self.desired.alignment = alignment
        await self.async_submit_desired()

    async def async_set_speed(self, speed: int) -> None:
        self.desired.flap_speed = speed
        await self.async_submit_desired()

    async def async_set_text(self, text: str) -> None:
        self.desired.input_text = text
        if self.desired.device_mode != MODE_TEXT:
            self.desired.device_mode = MODE_TEXT
        await self.async_submit_desired()

    async def async_set_countdown_datetime(self, value: datetime) -> None:
        if value.tzinfo is None:
            value = value.replace(tzinfo=timezone.utc)
        else:
            value = value.astimezone(timezone.utc)

        timezone_offset_minutes = 0
        if self.data:
            try:
                timezone_offset_minutes = int(self.data.get(ATTR_TIMEZONE_OFFSET, 0))
            except (TypeError, ValueError):
                timezone_offset_minutes = 0

        adjusted = int(value.timestamp() - (timezone_offset_minutes * 60))
        self.desired.countdown_unix = adjusted
        self.desired.device_mode = MODE_COUNTDOWN
        await self.async_submit_desired()
