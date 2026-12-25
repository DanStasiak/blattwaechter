"""Set-up: one click, one option."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.core import callback

from .const import CONF_ADMIN_ONLY, DOMAIN


def _schema(admin_only: bool) -> vol.Schema:
    return vol.Schema({vol.Required(CONF_ADMIN_ONLY, default=admin_only): bool})


class BlattwaechterConfigFlow(ConfigFlow, domain=DOMAIN):
    """Add the journal once."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask who may open it."""
        if user_input is not None:
            return self.async_create_entry(
                title="Blattwächter", data={}, options=user_input
            )
        return self.async_show_form(step_id="user", data_schema=_schema(False))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> BlattwaechterOptions:
        """Return the options."""
        return BlattwaechterOptions()


class BlattwaechterOptions(OptionsFlow):
    """Change who may open it."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """One switch."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        current = self.config_entry.options.get(CONF_ADMIN_ONLY, False)
        return self.async_show_form(step_id="init", data_schema=_schema(current))
