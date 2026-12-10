"""Constants for Hybrid AirTag."""

from homeassistant.const import Platform

DOMAIN = "hybrid_airtag"
PLATFORMS: list[Platform] = [Platform.SENSOR]
CONF_ACCOUNT_LABEL = "account_label"
DEFAULT_SCAN_INTERVAL = 300
