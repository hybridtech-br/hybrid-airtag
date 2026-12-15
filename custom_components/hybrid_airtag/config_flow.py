"""Config flow for Hybrid AirTag."""

from __future__ import annotations

import logging

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.helpers import selector

from .api import create_account, parse_accessories, session_state
from .const import CONF_ACCESSORIES, CONF_ACCOUNT_LABEL, CONF_ACCOUNT_STATE, DOMAIN

_LOGGER = logging.getLogger(__name__)


class HybridAirTagConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Configure an Apple account and imported Find My accessories."""

    VERSION = 2

    def __init__(self) -> None:
        self._account = None
        self._methods = []
        self._accessories = []
        self._selected_method = None
        self._account_label = "Apple Find My"
        self._reauth_entry = None

    async def async_step_user(self, user_input: dict | None = None):
        """Collect Apple credentials and accessory key JSON."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                self._accessories = parse_accessories(user_input["accessory_json"])
            except ValueError, TypeError, KeyError:
                errors["base"] = "invalid_accessory_file"
            else:
                try:
                    self._account, state = await create_account(
                        user_input["apple_id"],
                        user_input["password"],
                        self.hass.config.path("hybrid_airtag", "anisette.bin"),
                    )
                except Exception:  # noqa: BLE001
                    _LOGGER.warning("Apple account authentication could not be started")
                    errors["base"] = "cannot_connect"
                else:
                    self._account_label = user_input.get(CONF_ACCOUNT_LABEL, "Apple Find My")
                    from findmy import LoginState

                    if state == LoginState.LOGGED_IN:
                        return await self._async_create_authenticated_entry()
                    if state == LoginState.REQUIRE_2FA:
                        try:
                            self._methods = list(await self._account.get_2fa_methods())
                        except Exception:  # noqa: BLE001
                            await self._close_account()
                            errors["base"] = "cannot_connect"
                        else:
                            if self._methods:
                                return await self.async_step_auth_method()
                            await self._close_account()
                            errors["base"] = "no_2fa_methods"
                    else:
                        await self._close_account()
                        errors["base"] = "authentication_incomplete"

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_ACCOUNT_LABEL, default="Apple Find My"): str,
                    vol.Required("apple_id"): str,
                    vol.Required("password"): selector.TextSelector(
                        selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
                    ),
                    vol.Required("accessory_json"): selector.TextSelector(
                        selector.TextSelectorConfig(multiline=True)
                    ),
                }
            ),
            errors=errors,
        )

    async def async_step_reauth(self, entry_data: dict):
        """Start reauthentication for an existing entry."""
        self._reauth_entry = self._get_reauth_entry()
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input: dict | None = None):
        """Renew the existing account session without importing accessories."""
        from findmy import LoginState

        errors: dict[str, str] = {}
        stored_state = self._reauth_entry.data.get(CONF_ACCOUNT_STATE)
        account = stored_state.get("account") if isinstance(stored_state, dict) else None
        username = account.get("username") if isinstance(account, dict) else None
        if not isinstance(username, str) or not username.strip():
            await self._close_account()
            return self.async_abort(reason="invalid_auth")
        if user_input is not None:
            await self._close_account()
            try:
                self._account, state = await create_account(
                    username,
                    user_input["password"],
                    self.hass.config.path("hybrid_airtag", "anisette.bin"),
                )
                if state == LoginState.REQUIRE_2FA:
                    self._methods = list(await self._account.get_2fa_methods())
            except Exception:  # noqa: BLE001
                errors["base"] = "cannot_connect"
            else:
                if state == LoginState.LOGGED_IN:
                    return await self._async_create_authenticated_entry()
                if state == LoginState.REQUIRE_2FA:
                    if self._methods:
                        return await self.async_step_auth_method()
                    errors["base"] = "no_2fa_methods"
                else:
                    errors["base"] = "authentication_incomplete"
            await self._close_account()
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema(
                {
                    vol.Required("password"): selector.TextSelector(
                        selector.TextSelectorConfig(type=selector.TextSelectorType.PASSWORD)
                    ),
                }
            ),
            errors=errors,
        )

    async def async_step_auth_method(self, user_input: dict | None = None):
        """Choose a supported Apple two-factor method."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                index = int(user_input["method"])
                if not 0 <= index < len(self._methods):
                    raise ValueError("invalid_method")
                self._selected_method = self._methods[index]
                await self._selected_method.request()
            except Exception:  # noqa: BLE001
                errors["base"] = "cannot_connect"
            else:
                return await self.async_step_auth_code()

        choices = {
            str(index): getattr(method, "phone_number", "Dispositivo confiável")
            for index, method in enumerate(self._methods)
        }
        return self.async_show_form(
            step_id="auth_method",
            data_schema=vol.Schema({vol.Required("method"): vol.In(choices)}),
            errors=errors,
        )

    async def async_step_auth_code(self, user_input: dict | None = None):
        """Submit the Apple two-factor verification code."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                from findmy import LoginState

                state = await self._selected_method.submit(user_input["code"])
            except Exception:  # noqa: BLE001
                errors["base"] = "invalid_auth"
            else:
                if state == LoginState.LOGGED_IN:
                    return await self._async_create_authenticated_entry()
                errors["base"] = "invalid_auth"

        return self.async_show_form(
            step_id="auth_code",
            data_schema=vol.Schema({vol.Required("code"): str}),
            errors=errors,
        )

    def _detach_account(self):
        """Release references to the temporary session and its methods."""
        account = self._account
        self._account = None
        self._methods = []
        self._selected_method = None
        return account

    @callback
    def async_remove(self) -> None:
        """Release the temporary session when Home Assistant removes the flow."""
        if (account := self._detach_account()) is not None:
            self.hass.async_create_task(self._async_close_removed_account(account))

    @staticmethod
    async def _async_close_removed_account(account) -> None:
        """Close a removed session without logging sensitive exception details."""
        try:
            await account.close()
        except Exception:  # noqa: BLE001
            _LOGGER.warning("Temporary Apple session could not be closed")

    async def _close_account(self) -> None:
        """Close the temporary Apple session."""
        if (account := self._detach_account()) is not None:
            await account.close()

    async def _async_create_authenticated_entry(self):
        """Persist the authenticated session and accessory state."""
        try:
            account_state = session_state(self._account)
        finally:
            await self._close_account()
        if self._reauth_entry is not None:
            original = self._reauth_entry.data.get(CONF_ACCOUNT_STATE)
            original_id = self._session_identity(original)
            if original_id is None or original_id != self._session_identity(account_state):
                self._methods = []
                self._selected_method = None
                return self.async_abort(reason="invalid_auth")
            return self.async_update_reload_and_abort(
                self._reauth_entry,
                data_updates={CONF_ACCOUNT_STATE: account_state},
            )
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        return self.async_create_entry(
            title=self._account_label,
            data={
                CONF_ACCOUNT_STATE: account_state,
                CONF_ACCESSORIES: self._accessories,
            },
        )

    @staticmethod
    def _session_identity(state: dict | None) -> str | None:
        """Return the server-issued account identifier from a saved session."""
        login = state.get("login") if isinstance(state, dict) else None
        data = login.get("data") if isinstance(login, dict) else None
        dsid = data.get("dsid") if isinstance(data, dict) else None
        if isinstance(dsid, str) and dsid.strip():
            return dsid
        if isinstance(dsid, int) and not isinstance(dsid, bool) and dsid > 0:
            return str(dsid)
        return None

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Get the options flow."""
        return HybridAirTagOptionsFlow(config_entry)


class HybridAirTagOptionsFlow(config_entries.OptionsFlow):
    """Handle integration options."""

    def __init__(self, config_entry) -> None:
        self.config_entry = config_entry

    async def async_step_init(self, user_input: dict | None = None):
        """Manage options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({}),
        )
