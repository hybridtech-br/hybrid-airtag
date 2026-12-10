"""Constants for Hybrid AirTag."""

from homeassistant.const import Platform

DOMAIN = "hybrid_airtag"
PLATFORMS: list[Platform] = [Platform.DEVICE_TRACKER, Platform.SENSOR]
CONF_ACCOUNT_LABEL = "account_label"
CONF_ACCOUNT_STATE = "account_state"
CONF_ACCESSORIES = "accessories"
DEFAULT_SCAN_INTERVAL = 900
FINDMY_LIBRARY_VERSION = "0.10.2"
