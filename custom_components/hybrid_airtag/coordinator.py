"""Data update coordinator for Hybrid AirTag."""

from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta
from typing import Any

from findmy.errors import InvalidCredentialsError, UnauthorizedError
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryAuthFailed
from homeassistant.helpers.update_coordinator import (
    DataUpdateCoordinator,
    UpdateFailed,
)

from .api import restore_account, session_state
from .const import (
    CONF_ACCESSORIES,
    CONF_ACCOUNT_STATE,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)


def valid_coordinates(latitude: Any, longitude: Any) -> bool:
    """Reject missing, nonnumeric, nonfinite and out-of-range coordinates."""
    return (
        isinstance(latitude, (int, float))
        and not isinstance(latitude, bool)
        and isinstance(longitude, (int, float))
        and not isinstance(longitude, bool)
        and -90 <= latitude <= 90
        and -180 <= longitude <= 180
    )


def location_is_stale(timestamp: str | None, now: datetime) -> bool:
    """Flag reports older than two polling intervals or with invalid time."""
    try:
        age = now - datetime.fromisoformat(timestamp)
    except (TypeError, ValueError):
        return True
    return age < timedelta(0) or age > timedelta(seconds=2 * DEFAULT_SCAN_INTERVAL)


class HybridAirTagCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinate authenticated Find My location updates."""

    def __init__(self, hass: HomeAssistant, entry) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            config_entry=entry,
            update_interval=timedelta(seconds=DEFAULT_SCAN_INTERVAL),
            always_update=False,
        )
        self.entry = entry
        self._account = None
        self._accessories = list(entry.data[CONF_ACCESSORIES])

    async def async_setup(self) -> None:
        """Restore the authenticated Apple account."""
        identifiers = [item.get("identifier") for item in self._accessories]
        if any(not isinstance(value, str) or not value.strip() for value in identifiers):
            raise UpdateFailed("Invalid stored accessory identifier")
        if len(set(identifiers)) != len(identifiers):
            raise UpdateFailed("Duplicate stored accessory identifier")
        self._account = await restore_account(
            self.entry.data[CONF_ACCOUNT_STATE],
            self.hass.config.path("hybrid_airtag", "anisette.bin"),
        )

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch the latest report for each imported accessory."""
        if self._account is None:
            raise UpdateFailed("Apple account session is not available")

        from findmy import FindMyAccessory

        accessories = [FindMyAccessory.from_json(item["state"]) for item in self._accessories]
        try:
            reports = await self._account.fetch_location(accessories)
        except UnauthorizedError, InvalidCredentialsError:
            raise ConfigEntryAuthFailed("Apple session requires reauthentication") from None
        except ValueError as err:
            if str(err) == "No username or password specified":
                raise ConfigEntryAuthFailed("Apple session requires reauthentication") from None
            raise UpdateFailed("Unable to retrieve Find My reports") from None
        # Avoid exposing upstream exception messages containing account data.
        except Exception:  # noqa: BLE001
            raise UpdateFailed("Unable to retrieve Find My reports") from None

        previous_devices = self.data.get("devices", {}) if isinstance(self.data, dict) else {}
        devices: dict[str, dict[str, Any]] = {}
        updated_accessories = []
        now = datetime.now(UTC)
        for accessory, state in zip(accessories, self._accessories, strict=True):
            report = reports.get(accessory) if reports else None
            identifier = state["identifier"]
            previous = previous_devices.get(identifier, {})
            item: dict[str, Any] = {
                "name": accessory.name or state["name"],
                "identifier": identifier,
                "available": False,
                "location_is_stale": True,
            }
            if report is not None and valid_coordinates(report.latitude, report.longitude):
                item.update(
                    {
                        "available": True,
                        "location_is_stale": location_is_stale(report.timestamp.isoformat(), now),
                        "latitude": report.latitude,
                        "longitude": report.longitude,
                        "timestamp": report.timestamp.isoformat(),
                        "accuracy": report.horizontal_accuracy,
                        "confidence": report.confidence,
                        "status_byte": report.status,
                    }
                )
            elif valid_coordinates(previous.get("latitude"), previous.get("longitude")):
                item["available"] = True
                for key in (
                    "latitude",
                    "longitude",
                    "timestamp",
                    "accuracy",
                    "confidence",
                    "status_byte",
                ):
                    if key in previous:
                        item[key] = previous[key]

            devices[identifier] = item
            updated_accessories.append(
                {
                    "state": accessory.to_json(),
                    "name": accessory.name or state["name"],
                    "identifier": identifier,
                }
            )

        new_data = dict(self.entry.data)
        new_data[CONF_ACCOUNT_STATE] = session_state(self._account)
        new_data[CONF_ACCESSORIES] = updated_accessories
        if new_data != dict(self.entry.data):
            self.hass.config_entries.async_update_entry(self.entry, data=new_data)
            self._accessories = updated_accessories

        return {"status": "connected", "devices": devices}

    async def async_shutdown(self) -> None:
        """Close the Apple session."""
        if self._account is not None:
            await self._account.close()
            self._account = None
