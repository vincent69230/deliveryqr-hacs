"""Config flow de l'intégration DeliveryQR."""

from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import DeliveryQrApi, DeliveryQrApiError, DeliveryQrAuthError
from .const import (
    CONF_API_KEY,
    CONF_BASE_URL,
    CONF_WEBHOOK_ID,
    CONF_WEBHOOK_SECRET,
    DEFAULT_BASE_URL,
    DOMAIN,
)

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_API_KEY): str,
        vol.Optional(CONF_BASE_URL, default=DEFAULT_BASE_URL): str,
        vol.Optional(CONF_WEBHOOK_ID, default=""): str,
        vol.Optional(CONF_WEBHOOK_SECRET, default=""): str,
    }
)


class DeliveryQrConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Flow de configuration : clé API DeliveryQR + webhook HMAC optionnel."""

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
                async_get_clientsession(self.hass),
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
                        CONF_BASE_URL: user_input.get(CONF_BASE_URL, DEFAULT_BASE_URL).strip(),
                        CONF_WEBHOOK_ID: user_input.get(CONF_WEBHOOK_ID, "").strip(),
                        CONF_WEBHOOK_SECRET: user_input.get(CONF_WEBHOOK_SECRET, "").strip(),
                    },
                )
        return self.async_show_form(step_id="user", data_schema=STEP_USER_SCHEMA, errors=errors)
