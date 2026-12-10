"""Small async adapter around the public FindMy.py API.

This module deliberately does not implement Apple login or 2FA. It provides
the boundary used by the integration once account state and accessory keys
have been obtained through a separately validated setup flow.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any


class FindMyApi:
    """Adapter for querying and decrypting Find My location reports."""

    def __init__(self, account: Any) -> None:
        """Store an authenticated FindMy.py account instance."""
        self._account = account

    @classmethod
    def from_account_state(
        cls,
        account_state: dict[str, Any],
        anisette_libs_path: str,
    ) -> FindMyApi:
        """Restore an existing async account session from serialized state."""
        from findmy import AsyncAppleAccount

        account = AsyncAppleAccount.from_json(
            account_state,
            anisette_libs_path=anisette_libs_path,
        )
        return cls(account)

    async def async_fetch_accessory_location(
        self,
        accessory_state: dict[str, Any],
    ) -> tuple[dict[str, Any] | None, dict[str, Any]]:
        """Fetch the newest decrypted location and updated accessory state."""
        from findmy import FindMyAccessory

        accessory = FindMyAccessory.from_json(accessory_state)
        report = await self._account.fetch_location(accessory)

        if report is None:
            return None, accessory.to_json()

        location = {
            "latitude": report.latitude,
            "longitude": report.longitude,
            "timestamp": report.timestamp.isoformat(),
            "horizontal_accuracy": report.horizontal_accuracy,
            "confidence": report.confidence,
            "status": report.status,
        }
        return location, accessory.to_json()

    def export_account_state(self) -> dict[str, Any]:
        """Return serializable account state for secure HA storage."""
        return self._account.to_json()

    async def async_close(self) -> None:
        """Close the underlying HTTP/session resources."""
        await self._account.close()


def normalize_timestamp(value: datetime) -> str:
    """Return an ISO-8601 timestamp for Home Assistant."""
    return value.isoformat()
