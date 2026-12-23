"""Config flow ultra-simplifié de l'intégration DeliveryQR (une seule clé)."""

from __future__ import annotations

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.core import callback
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .api import DeliveryQrApiError, DeliveryQrAuthError, async_resolve_account
from .const import CONF_API_KEY, CONF_BASE_URL, DOMAIN

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_API_KEY): str,
    }
)


class DeliveryQrConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Connexion en 1 étape : coller uniquement la clé Home Assistant."""

    VERSION = 1

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return None

    async def async_step_user(self, user_input=None) -> FlowResult:
        errors = {}
        if user_input is not None:
            clean_key = user_input[CONF_API_KEY].strip()
            try:
                base_url, me = await async_resolve_account(
                    clean_key,
                    async_get_clientsession(self.hass),
                )
            except DeliveryQrAuthError:
                errors["base"] = "invalid_auth"
            except DeliveryQrApiError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(me["account"])
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title="DeliveryQR",
                    data={
                        CONF_API_KEY: clean_key,
                        CONF_BASE_URL: base_url,
                    },
                )
        return self.async_show_form(step_id="user", data_schema=STEP_USER_SCHEMA, errors=errors)
