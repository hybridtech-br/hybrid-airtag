"""Offline reauthentication flow tests."""

import importlib.util
import sys
from pathlib import Path
from types import ModuleType, SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from findmy import LoginState


class Flow:
    """Minimal config flow interface."""

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__()


@pytest.fixture
def flow_module(monkeypatch):
    """Load the actual flow without installing Home Assistant."""
    root = Path(__file__).resolve().parents[1] / "custom_components" / "hybrid_airtag"
    selector = SimpleNamespace(
        TextSelector=Mock(),
        TextSelectorConfig=Mock(),
        TextSelectorType=SimpleNamespace(PASSWORD="password"),
    )
    modules = {
        "reauth_lab": {"__path__": [str(root)]},
        "reauth_lab.const": {
            "CONF_ACCESSORIES": "accessories",
            "CONF_ACCOUNT_LABEL": "account_label",
            "CONF_ACCOUNT_STATE": "account_state",
            "DOMAIN": "hybrid_airtag",
        },
        "homeassistant": {"config_entries": SimpleNamespace(ConfigFlow=Flow, OptionsFlow=Flow)},
        "homeassistant.core": {"callback": lambda fn: fn},
        "homeassistant.helpers": {"selector": selector},
        "voluptuous": {"Schema": Mock(), "Required": lambda key: key, "In": Mock()},
    }
    for name, attrs in modules.items():
        module = ModuleType(name)
        vars(module).update(attrs)
        monkeypatch.setitem(sys.modules, name, module)
    spec = importlib.util.spec_from_file_location("reauth_lab.config_flow", root / "config_flow.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.asyncio
@pytest.mark.parametrize("two_factor", [False, True])
async def test_reauth_preserves_accessories(flow_module, monkeypatch, two_factor):
    flow = flow_module.HybridAirTagConfigFlow()
    entry = SimpleNamespace(
        data={
            "account_state": {
                "account": {"username": "lab@example.invalid"},
                "login": {"data": {"dsid": "123"}},
            },
            "accessories": [{"identifier": "lab"}],
        }
    )
    flow._reauth_entry = entry
    flow.hass = SimpleNamespace(config=SimpleNamespace(path=Mock(return_value="unused")))
    flow.async_show_form = Mock(side_effect=lambda **kwargs: kwargs)
    flow.async_update_reload_and_abort = Mock(return_value={"type": "abort"})
    method = SimpleNamespace(
        request=AsyncMock(), submit=AsyncMock(return_value=LoginState.LOGGED_IN)
    )
    account = SimpleNamespace(
        close=AsyncMock(),
        get_2fa_methods=AsyncMock(return_value=[method]),
        to_json=Mock(
            return_value={
                "account": {"password": "synthetic"},
                "login": {"data": {"dsid": "123"}},
            }
        ),
    )
    state = LoginState.REQUIRE_2FA if two_factor else LoginState.LOGGED_IN
    create = AsyncMock(return_value=(account, state))
    monkeypatch.setattr(flow_module, "create_account", create)
    result = await flow.async_step_reauth_confirm({"password": "synthetic"})
    if two_factor:
        assert result["step_id"] == "auth_method"
        result = await flow.async_step_auth_method({"method": "0"})
        assert result["step_id"] == "auth_code"
        result = await flow.async_step_auth_code({"code": "000000"})
        method.request.assert_awaited_once()
        method.submit.assert_awaited_once_with("000000")
    assert result == {"type": "abort"}
    flow.async_update_reload_and_abort.assert_called_once_with(
        entry,
        data_updates={
            "account_state": {"account": {"password": None}, "login": {"data": {"dsid": "123"}}}
        },
    )
    assert entry.data["accessories"] == [{"identifier": "lab"}]
    account.close.assert_awaited_once()
    assert flow._account is None


@pytest.mark.asyncio
@pytest.mark.parametrize("method_index", ["-1", "1", "invalid"])
async def test_reject_invalid_method(flow_module, method_index):
    flow = flow_module.HybridAirTagConfigFlow()
    method = SimpleNamespace(request=AsyncMock())
    flow._methods = [method]
    flow.async_show_form = Mock(side_effect=lambda **kwargs: kwargs)
    flow._async_create_authenticated_entry = AsyncMock()
    result = await flow.async_step_auth_method({"method": method_index})
    assert result["step_id"] == "auth_method"
    assert result["errors"] == {"base": "cannot_connect"}
    assert flow._selected_method is None
    method.request.assert_not_awaited()
    flow._async_create_authenticated_entry.assert_not_awaited()


@pytest.mark.asyncio
async def test_reject_invalid_code(flow_module):
    flow = flow_module.HybridAirTagConfigFlow()
    flow._selected_method = SimpleNamespace(submit=AsyncMock(return_value=LoginState.REQUIRE_2FA))
    flow.async_show_form = Mock(side_effect=lambda **kwargs: kwargs)
    flow._async_create_authenticated_entry = AsyncMock()
    result = await flow.async_step_auth_code({"code": "000000"})
    assert result["step_id"] == "auth_code"
    assert result["errors"] == {"base": "invalid_auth"}
    flow._selected_method.submit.assert_awaited_once_with("000000")
    flow._async_create_authenticated_entry.assert_not_awaited()


@pytest.mark.asyncio
async def test_reauth_rejects_different_identity(flow_module):
    flow = flow_module.HybridAirTagConfigFlow()
    flow._reauth_entry = SimpleNamespace(
        data={"account_state": {"login": {"data": {"dsid": "123"}}}}
    )
    account = SimpleNamespace(
        close=AsyncMock(),
        to_json=Mock(return_value={"login": {"data": {"dsid": "456"}}}),
    )
    flow._account = account
    flow.async_abort = Mock(return_value={"type": "abort"})
    flow.async_update_reload_and_abort = Mock()
    assert await flow._async_create_authenticated_entry() == {"type": "abort"}
    flow.async_abort.assert_called_once_with(reason="invalid_auth")
    flow.async_update_reload_and_abort.assert_not_called()
    account.close.assert_awaited_once()
    assert flow._account is None
