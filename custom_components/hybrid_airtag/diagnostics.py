"""Privacy-preserving diagnostics for Hybrid AirTag."""

from homeassistant.core import HomeAssistant

from . import HybridAirTagConfigEntry
from .const import CONF_ACCESSORIES, FINDMY_LIBRARY_VERSION


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: HybridAirTagConfigEntry
) -> dict:
    """Return only explicitly permitted aggregate diagnostic information."""
    coordinator = getattr(entry, "runtime_data", None)
    data = getattr(coordinator, "data", None)
    devices = data.get("devices", {}) if isinstance(data, dict) else {}
    return {
        "findmy_version": FINDMY_LIBRARY_VERSION,
        "config_version": entry.version,
        "accessory_count": len(entry.data.get(CONF_ACCESSORIES, [])),
        "available_count": sum(
            1 for device in devices.values() if device.get("available") is True
        ),
        "last_update_success": getattr(coordinator, "last_update_success", False) is True,
    }
