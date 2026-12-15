"""Hybrid AirTag integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN, PLATFORMS
from .coordinator import HybridAirTagCoordinator

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type HybridAirTagConfigEntry = ConfigEntry[HybridAirTagCoordinator]


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Set up the integration (config-entry only)."""
    return True


async def async_setup_entry(hass: HomeAssistant, entry: HybridAirTagConfigEntry) -> bool:
    """Set up Hybrid AirTag from a config entry."""
    coordinator = HybridAirTagCoordinator(hass, entry)
    try:
        await coordinator.async_setup()
        await coordinator.async_config_entry_first_refresh()
        entry.runtime_data = coordinator
        await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    except BaseException:
        await coordinator.async_shutdown()
        raise
    return True


async def async_unload_entry(hass: HomeAssistant, entry: HybridAirTagConfigEntry) -> bool:
    """Unload a config entry."""
    coordinator = entry.runtime_data
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        await coordinator.async_shutdown()
    return unloaded
