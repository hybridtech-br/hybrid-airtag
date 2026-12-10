"""Data update coordinator for Hybrid AirTag."""

from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class HybridAirTagCoordinator(DataUpdateCoordinator[dict[str, object]]):
    """Coordinate updates from the Find My service."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
        )

    async def _async_update_data(self) -> dict[str, object]:
        """Fetch data.

        Apple Find My account setup is intentionally deferred until the key
        acquisition and authentication design has been validated.
        """
        return {"status": "not_configured", "accessories": []}
