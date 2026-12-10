"""Device tracker platform for imported Find My accessories."""

from __future__ import annotations

from homeassistant.components.device_tracker import SourceType
from homeassistant.components.device_tracker.config_entry import TrackerEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import HybridAirTagConfigEntry
from .const import DOMAIN
from .coordinator import HybridAirTagCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: HybridAirTagConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up a tracker entity for every imported accessory."""
    coordinator = entry.runtime_data
    async_add_entities(
        HybridAirTagTracker(coordinator, identifier)
        for identifier in coordinator.data["devices"]
    )


class HybridAirTagTracker(
    CoordinatorEntity[HybridAirTagCoordinator],
    TrackerEntity,
):
    """Represent an AirTag using its latest Find My report."""

    _attr_source_type = SourceType.GPS
    _attr_has_entity_name = True

    def __init__(
        self,
        coordinator: HybridAirTagCoordinator,
        identifier: str,
    ) -> None:
        """Initialize the tracker."""
        super().__init__(coordinator)
        self._identifier = identifier
        device = coordinator.data["devices"][identifier]
        self._attr_name = device["name"]
        self._attr_unique_id = f"{DOMAIN}_{identifier}"

    @property
    def latitude(self) -> float | None:
        """Return the last reported latitude."""
        return self._device.get("latitude")

    @property
    def longitude(self) -> float | None:
        """Return the last reported longitude."""
        return self._device.get("longitude")

    @property
    def location_accuracy(self) -> int:
        """Return reported horizontal accuracy."""
        return int(self._device.get("accuracy", 0))

    @property
    def available(self) -> bool:
        """Keep the entity available when Apple has no fresh report."""
        return self._identifier in self.coordinator.data["devices"]

    @property
    def extra_state_attributes(self) -> dict:
        """Expose report metadata without exposing cryptographic keys."""
        return {
            key: value
            for key, value in self._device.items()
            if key not in {"latitude", "longitude", "name", "identifier"}
        }

    @property
    def _device(self) -> dict:
        """Return the latest report for this accessory."""
        return self.coordinator.data["devices"].get(self._identifier, {})
