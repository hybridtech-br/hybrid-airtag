"""Offline tests for config entry migration."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock

import pytest


@pytest.fixture
def integration(monkeypatch):
    """Load the integration with isolated Home Assistant interface doubles."""
    root = Path(__file__).resolve().parents[1] / "custom_components" / "hybrid_airtag"
    modules = {
        "homeassistant": {},
        "homeassistant.config_entries": {"ConfigEntry": dict},
        "homeassistant.core": {"HomeAssistant": object},
        "homeassistant.helpers": {
            "config_validation": SimpleNamespace(config_entry_only_config_schema=Mock())
        },
        "migration_lab.const": {
            "CONF_ACCOUNT_STATE": "account_state",
            "DOMAIN": "hybrid_airtag",
            "PLATFORMS": [],
        },
        "migration_lab.coordinator": {"HybridAirTagCoordinator": object},
    }
    for name, attrs in modules.items():
        module = ModuleType(name)
        vars(module).update(attrs)
        monkeypatch.setitem(sys.modules, name, module)
    spec = importlib.util.spec_from_file_location(
        "migration_lab", root / "__init__.py", submodule_search_locations=[str(root)]
    )
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    return module


@pytest.mark.asyncio
async def test_migrate_legacy_entry(integration):
    original = {
        "account_state": {"account": {"password": "synthetic"}, "login": {"state": 3}},
        "accessories": [{"identifier": "lab"}],
    }
    entry = SimpleNamespace(version=1, data=original)
    hass = SimpleNamespace(config_entries=Mock())
    assert await integration.async_migrate_entry(hass, entry) is True
    update = hass.config_entries.async_update_entry
    update.assert_called_once()
    assert update.call_args.args == (entry,)
    assert update.call_args.kwargs == {
        "version": 2,
        "data": {
            "account_state": {"account": {"password": None}, "login": {"state": 3}},
            "accessories": [{"identifier": "lab"}],
        },
    }
    assert original["account_state"]["account"]["password"] == "synthetic"


@pytest.mark.asyncio
@pytest.mark.parametrize(("version", "expected"), [(2, True), (3, False)])
async def test_migration_version_guard(integration, version, expected):
    entry = SimpleNamespace(version=version, data={})
    hass = SimpleNamespace(config_entries=Mock())
    assert await integration.async_migrate_entry(hass, entry) is expected
    hass.config_entries.async_update_entry.assert_not_called()
