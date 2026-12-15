"""Hybrid AirTag integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv

from .api import redact_account_state
from .const import CONF_ACCOUNT_STATE, DOMAIN, PLATFORMS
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


async def async_migrate_entry(hass: HomeAssistant, entry: HybridAirTagConfigEntry) -> bool:
    """Remove legacy persisted passwords before loading the entry."""
    if entry.version > 2:
        return False
    if entry.version == 1:
        data = dict(entry.data)
        data[CONF_ACCOUNT_STATE] = redact_account_state(data[CONF_ACCOUNT_STATE])
        hass.config_entries.async_update_entry(entry, data=data, version=2)
    return True
