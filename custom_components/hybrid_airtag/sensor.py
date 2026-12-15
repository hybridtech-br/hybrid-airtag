"""Diagnostic sensor platform for Hybrid AirTag."""

from __future__ import annotations

from homeassistant.components.sensor import SensorEntity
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
    """Set up the integration status sensor."""
    async_add_entities([HybridAirTagStatusSensor(entry.runtime_data)])


class HybridAirTagStatusSensor(
    CoordinatorEntity[HybridAirTagCoordinator],
    SensorEntity,
):
    """Expose the connection status."""

    _attr_has_entity_name = True
    _attr_name = "Integration status"
    _attr_icon = "mdi:tag-outline"

    def __init__(self, coordinator: HybridAirTagCoordinator) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{DOMAIN}_status"

    @property
    def native_value(self) -> str:
        """Return current integration status."""
        return str(self.coordinator.data.get("status", "unknown"))

    @property
    def extra_state_attributes(self) -> dict:
        """Expose aggregate location availability without individual locations."""
        devices = self.coordinator.data.get("devices", {})
        available = [device for device in devices.values() if device.get("available")]
        stale = sum(bool(device.get("location_is_stale", True)) for device in available)
        return {
            "accessory_count": len(devices),
            "available_count": len(available),
            "recent_location_count": len(available) - stale,
            "stale_location_count": stale,
            "no_location_count": len(devices) - len(available),
        }
