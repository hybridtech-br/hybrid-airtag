"""Async adapter for the FindMy.py library."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from findmy import AsyncAppleAccount, FindMyAccessory, LocalAnisetteProvider


def parse_accessories(raw_json: str) -> list[dict[str, Any]]:
    """Validate one accessory JSON document or a JSON array of documents."""
    payload = json.loads(raw_json)
    if isinstance(payload, dict):
        payload = [payload]
    if not isinstance(payload, list) or not payload:
        raise ValueError("accessory_json_invalid")

    accessories: list[dict[str, Any]] = []
    identifiers: set[str] = set()
    for item in payload:
        if not isinstance(item, dict):
            raise TypeError("accessory_json_invalid")
        accessory = FindMyAccessory.from_json(item)
        identifier = accessory.identifier or accessory.name or "AirTag"
        if identifier in identifiers:
            raise ValueError("duplicate_accessory_identifier")
        identifiers.add(identifier)
        accessories.append(
            {
                "state": accessory.to_json(),
                "name": accessory.name or accessory.identifier or "AirTag",
                "identifier": identifier,
            }
        )
    return accessories


async def create_account(
    username: str,
    password: str,
    anisette_libs_path: str,
) -> tuple[AsyncAppleAccount, Any]:
    """Create an Apple account and start the login flow."""
    Path(anisette_libs_path).parent.mkdir(parents=True, exist_ok=True)
    provider = LocalAnisetteProvider(libs_path=Path(anisette_libs_path))
    account = AsyncAppleAccount(provider)
    try:
        state = await account.login(username, password)
    except Exception:
        await account.close()
        raise
    return account, state


async def restore_account(
    state: dict[str, Any],
    anisette_libs_path: str,
) -> AsyncAppleAccount:
    """Restore a previously authenticated Apple account."""
    return AsyncAppleAccount.from_json(
        state,
        anisette_libs_path=anisette_libs_path,
    )


def session_state(account: AsyncAppleAccount) -> dict[str, Any]:
    """Serialize a session without persisting the Apple password."""
    return redact_account_state(account.to_json())


def redact_account_state(state: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of the session state without the stored password."""
    result = dict(state)
    if isinstance(result.get("account"), dict):
        result["account"] = {**result["account"], "password": None}
    return result
