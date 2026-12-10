"""Config flow for Hybrid AirTag."""

from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback

from .const import CONF_ACCOUNT_LABEL, DOMAIN


class HybridAirTagConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Hybrid AirTag."""

    VERSION = 1

    async def async_step_user(self, user_input: dict | None = None):
        """Set up the integration."""
        errors: dict[str, str] = {}
        if user_input is not None:
            await self.async_set_unique_id(DOMAIN)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(
                title=user_input[CONF_ACCOUNT_LABEL],
                data=user_input,
            )

        schema = vol.Schema(
            {
                vol.Required(CONF_ACCOUNT_LABEL, default="Apple Find My"): str,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Get the options flow."""
        return HybridAirTagOptionsFlow()


class HybridAirTagOptionsFlow(config_entries.OptionsFlow):
    """Handle options."""

    async def async_step_init(self, user_input: dict | None = None):
        """Manage options."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=vol.Schema({}),
        )
