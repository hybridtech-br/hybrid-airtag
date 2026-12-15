"""Offline tests of the diagnostic export boundary."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace

import pytest


@pytest.fixture
def diagnostics(monkeypatch):
    """Load diagnostics with minimal Home Assistant interface doubles."""
    root = Path(__file__).resolve().parents[1] / "custom_components" / "hybrid_airtag"
    package = ModuleType("diagnostics_lab")
    package.__path__ = [str(root)]
    package.HybridAirTagConfigEntry = object
    core = ModuleType("homeassistant.core")
    core.HomeAssistant = object
    const = ModuleType("diagnostics_lab.const")
    const.CONF_ACCESSORIES = "accessories"
    const.FINDMY_LIBRARY_VERSION = "0.10.2"
    monkeypatch.setitem(sys.modules, package.__name__, package)
    monkeypatch.setitem(sys.modules, core.__name__, core)
    monkeypatch.setitem(sys.modules, const.__name__, const)
    spec = importlib.util.spec_from_file_location(
        "diagnostics_lab.diagnostics", root / "diagnostics.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.asyncio
async def test_diagnostics_exports_only_aggregate_fields(diagnostics):
    entry = SimpleNamespace(
        version=2,
        data={
            "account_state": {"password": "synthetic-secret", "token": "synthetic-token"},
            "accessories": [{"state": {"private_key": "synthetic-key"}}],
        },
        runtime_data=SimpleNamespace(
            data={
                "devices": {
                    "synthetic-id": {"available": True, "latitude": 1.0, "longitude": 2.0}
                }
            },
            last_update_success=True,
        ),
    )
    assert await diagnostics.async_get_config_entry_diagnostics(None, entry) == {
        "findmy_version": "0.10.2",
        "config_version": 2,
        "accessory_count": 1,
        "available_count": 1,
        "last_update_success": True,
    }


@pytest.mark.asyncio
async def test_diagnostics_without_runtime_data(diagnostics):
    entry = SimpleNamespace(version=2, data={"accessories": []})
    result = await diagnostics.async_get_config_entry_diagnostics(None, entry)
    assert result["available_count"] == 0
    assert result["last_update_success"] is False
