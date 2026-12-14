"""Config flow de l'intégration DeliveryQR."""

from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult

from .api import DeliveryQrApi, DeliveryQrAuthError, DeliveryQrApiError
from .const import CONF_API_KEY, CONF_BASE_URL, DEFAULT_BASE_URL, DOMAIN

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_API_KEY): str,
        vol.Optional(CONF_BASE_URL, default=DEFAULT_BASE_URL): str,
    }
)


class DeliveryQrConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Flow de configuration : saisir la clé API DeliveryQR (scope ha:read)."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return None

    async def async_step_user(self, user_input=None) -> FlowResult:
        errors = {}
        if user_input is not None:
            api = DeliveryQrApi(
                user_input[CONF_API_KEY].strip(),
                user_input.get(CONF_BASE_URL, DEFAULT_BASE_URL),
                self.hass.helpers.aiohttp_client.async_get_clientsession(),
            )
            try:
                me = await api.async_check()
            except DeliveryQrAuthError:
                errors["base"] = "invalid_auth"
            except DeliveryQrApiError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(me["account"])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"DeliveryQR ({me['key_prefix']}…)",
                    data={
                        CONF_API_KEY: user_input[CONF_API_KEY].strip(),
                        CONF_BASE_URL: user_input.get(CONF_BASE_URL, DEFAULT_BASE_URL),
                    },
                )
        return self.async_show_form(step_id="user", data_schema=STEP_USER_SCHEMA, errors=errors)
