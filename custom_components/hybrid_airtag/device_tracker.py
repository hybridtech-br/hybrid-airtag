"""Device tracker platform for imported Find My accessories."""

from __future__ import annotations

from homeassistant.components.device_tracker import SourceType, TrackerEntity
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
        HybridAirTagTracker(coordinator, identifier) for identifier in coordinator.data["devices"]
    )


class HybridAirTagTracker(CoordinatorEntity[HybridAirTagCoordinator], TrackerEntity):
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
        accuracy = self._device.get("accuracy")
        if (
            isinstance(accuracy, (int, float))
            and not isinstance(accuracy, bool)
            and 0 <= accuracy < float("inf")
        ):
            return int(accuracy)
        return 0

    @property
    def available(self) -> bool:
        """Reflect coordinator health and accessory registration."""
        return (
            super().available
            and self._device.get("available", False)
            and self.latitude is not None
            and self.longitude is not None
        )

    @property
    def extra_state_attributes(self) -> dict:
        """Expose report metadata without exposing cryptographic keys."""
        return {
            key: self._device[key]
            for key in (
                "timestamp",
                "accuracy",
                "confidence",
                "status_byte",
                "location_is_stale",
                "available",
            )
            if key in self._device
        }

    @property
    def _device(self) -> dict:
        """Return the latest report for this accessory."""
        return self.coordinator.data["devices"].get(self._identifier, {})
