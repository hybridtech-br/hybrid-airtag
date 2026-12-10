"""Data update coordinator for Hybrid AirTag."""

from __future__ import annotations

from datetime import timedelta
import logging

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .const import DOMAIN

_LOGGER = logging.getLogger(__name__)


class HybridAirTagCoordinator(DataUpdateCoordinator[dict[str, object]]):
    """Coordinate updates from the Find My service."""

    def __init__(self, hass: HomeAssistant) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=300),
        )

    async def _async_update_data(self) -> dict[str, object]:
        """Fetch data.

        Apple Find My connectivity is intentionally not implemented in this scaffold.
        """
        return {"status": "not_configured", "accessories": []}
