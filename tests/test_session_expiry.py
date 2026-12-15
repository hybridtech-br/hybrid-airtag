"""Offline coordinator authentication failure tests."""

import importlib.util
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from findmy.errors import InvalidCredentialsError, UnauthorizedError


class AuthFailed(Exception):
    """Stand-in for Home Assistant authentication failure."""


class UpdateFailed(Exception):
    """Stand-in for Home Assistant update failure."""


@pytest.fixture
def coordinator(monkeypatch):
    """Load the real coordinator with minimal interface doubles."""
    root = Path(__file__).resolve().parents[1] / "custom_components" / "hybrid_airtag"
    modules = {
        "expiry_lab": {"__path__": [str(root)]},
        "expiry_lab.const": {
            "CONF_ACCESSORIES": "accessories",
            "CONF_ACCOUNT_STATE": "account_state",
            "DEFAULT_SCAN_INTERVAL": 900,
            "DOMAIN": "hybrid_airtag",
        },
        "homeassistant.core": {"HomeAssistant": object},
        "homeassistant.exceptions": {"ConfigEntryAuthFailed": AuthFailed},
        "homeassistant.helpers.update_coordinator": {
            "DataUpdateCoordinator": dict,
            "UpdateFailed": UpdateFailed,
        },
    }
    for name, attrs in modules.items():
        module = ModuleType(name)
        vars(module).update(attrs)
        monkeypatch.setitem(sys.modules, name, module)
    spec = importlib.util.spec_from_file_location("expiry_lab.coordinator", root / "coordinator.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.HybridAirTagCoordinator


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (UnauthorizedError("synthetic"), AuthFailed),
        (InvalidCredentialsError("synthetic"), AuthFailed),
        (ValueError("No username or password specified"), AuthFailed),
        (ValueError("synthetic"), UpdateFailed),
        (OSError("synthetic"), UpdateFailed),
    ],
)
async def test_session_error_classification(coordinator, error, expected):
    instance = SimpleNamespace(
        _account=SimpleNamespace(fetch_location=AsyncMock(side_effect=error)),
        _accessories=[],
    )
    with pytest.raises(expected) as raised:
        await coordinator._async_update_data(instance)
    assert "synthetic" not in str(raised.value)
    assert raised.value.__suppress_context__ is True


def test_location_validation(coordinator):
    # The fixture loads the module directly without registering it.
    validate = coordinator._async_update_data.__globals__["valid_coordinates"]
    stale = coordinator._async_update_data.__globals__["location_is_stale"]
    assert validate(0, 0)
    assert validate(-90, 180)
    for latitude, longitude in [
        (91, 0),
        (0, -181),
        (float("nan"), 0),
        (0, float("inf")),
        (None, 0),
        (True, 0),
    ]:
        assert not validate(latitude, longitude)
    now = datetime(2026, 12, 15, tzinfo=UTC)
    assert not stale(now.isoformat(), now)
    assert stale((now - timedelta(minutes=31)).isoformat(), now)
    assert stale((now + timedelta(seconds=1)).isoformat(), now)
    assert stale(None, now)
