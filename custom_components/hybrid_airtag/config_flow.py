"""Config flow for Hybrid AirTag."""

from __future__ import annotations

import logging

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback

from .api import create_account, parse_accessories
from .const import (
    CONF_ACCESSORIES,
    CONF_ACCOUNT_LABEL,
    CONF_ACCOUNT_STATE,
    DOMAIN,
)

_LOGGER = logging.getLogger(__name__)


class HybridAirTagConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Configure an Apple account and imported Find My accessories."""

    VERSION = 1

    def __init__(self) -> None:
        self._account = None
        self._methods = []
        self._accessories = []
        self._selected_method = None
        self._account_label = "Apple Find My"

    async def async_step_user(self, user_input: dict | None = None):
        """Collect Apple credentials and accessory key JSON."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                self._accessories = parse_accessories(user_input["accessory_json"])
            except (ValueError, TypeError, KeyError):
                errors["base"] = "invalid_accessory_file"
            else:
                try:
                    self._account, state = await create_account(
                        user_input["apple_id"],
                        user_input["password"],
                        self.hass.config.path("hybrid_airtag", "anisette.bin"),
                    )
                except Exception:
                    _LOGGER.warning("Apple account authentication could not be started")
                    errors["base"] = "cannot_connect"
                else:
                    self._account_label = user_input.get(
                        CONF_ACCOUNT_LABEL, "Apple Find My"
                    )
                    from findmy import LoginState

                    if state == LoginState.LOGGED_IN:
                        return await self._async_create_authenticated_entry()
                    if state == LoginState.REQUIRE_2FA:
                        try:
                            self._methods = list(await self._account.get_2fa_methods())
                        except Exception:
                            await self._account.close()
                            self._account = None
                            errors["base"] = "cannot_connect"
                        else:
                            if self._methods:
                                return await self.async_step_auth_method()
                            errors["base"] = "no_2fa_methods"
                    else:
                        errors["base"] = "authentication_incomplete"

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_ACCOUNT_LABEL, default="Apple Find My"): str,
                    vol.Required("apple_id"): str,
                    vol.Required("password"): str,
                    vol.Required("accessory_json"): str,
                }
            ),
            errors=errors,
            description_placeholders={
                "instructions": (
                    "Cole o conteúdo JSON exportado pelo FindMy.py no Mac. "
                    "A senha Apple é usada apenas durante esta autenticação."
                )
            },
        )

    async def async_step_auth_method(self, user_input: dict | None = None):
        """Choose a supported Apple two-factor method."""
        errors: dict[str, str] = {}
        if user_input is not None:
            try:
                index = int(user_input["method"])
                self._selected_method = self._methods[index]
                await self._selected_method.request()
            except (ValueError, IndexError, Exception):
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
            except Exception:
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

    async def _async_create_authenticated_entry(self):
        """Persist only the authenticated session and accessory state."""
        account_state = self._account.to_json()
        await self._account.close()
        self._account = None
        await self.async_set_unique_id(DOMAIN)
        self._abort_if_unique_id_configured()
        return self.async_create_entry(
            title=self._account_label,
            data={
                CONF_ACCOUNT_STATE: account_state,
                CONF_ACCESSORIES: self._accessories,
            },
        )

    async def async_step_import(self, user_input: dict | None = None):
        """Reserved for future accessory imports into an existing entry."""
        return self.async_abort(reason="not_supported")

    async def async_step_reauth(self, user_input: dict | None = None):
        """Reauthentication is not yet supported."""
        return self.async_abort(reason="reauth_not_supported")

    async def async_step_reconfigure(self, user_input: dict | None = None):
        """Reconfiguration is not yet supported."""
        return self.async_abort(reason="reconfigure_not_supported")

    async def async_on_unload(self) -> None:
        """Close a pending Apple session if the flow is abandoned."""
        if self._account is not None:
            await self._account.close()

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
