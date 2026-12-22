"""Client API v1 DeliveryQR pour Home Assistant (HACS)."""

from __future__ import annotations

import aiohttp

from .const import MAX_CONSIGNE_LENGTH


class DeliveryQrApiError(Exception):
    """Erreur API DeliveryQR."""


class DeliveryQrAuthError(DeliveryQrApiError):
    """Jeton de connexion invalide ou révoqué (401)."""


class DeliveryQrApi:
    """Client épuré pour /api/v1/ha/* (Statut du jour & Message de consigne)."""

    def __init__(self, api_key: str, base_url: str, session: aiohttp.ClientSession) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._session = session

    async def _request(self, method: str, path: str, payload: dict | None = None) -> dict:
        url = f"{self._base_url}{path}"
        headers = {"Authorization": f"Bearer {self._api_key}"}
        try:
            async with self._session.request(method, url, headers=headers, json=payload, timeout=15) as resp:
                if resp.status == 401:
                    raise DeliveryQrAuthError("Jeton de connexion Home Assistant invalide ou révoqué")
                if resp.status == 429:
                    raise DeliveryQrApiError("Rate limit dépassé (60 req/min)")
                if resp.status >= 400:
                    raise DeliveryQrApiError(f"HTTP {resp.status} sur {path}")
                return await resp.json()
        except aiohttp.ClientError as err:
            raise DeliveryQrApiError(f"Erreur réseau: {err}") from err

    async def async_check(self) -> dict:
        """Vérifie le jeton via GET /api/v1/ha/me."""
        return await self._request("GET", "/api/v1/ha/me")

    async def async_get_daily_status(self) -> dict:
        """Lit le statut du jour (present / absent)."""
        return await self._request("GET", "/api/v1/ha/daily-status")

    async def async_set_daily_status(self, status: str) -> dict:
        """Modifie le statut du jour (present / absent, scope ha:write)."""
        return await self._request("POST", "/api/v1/ha/daily-status", {"daily_status": status})

    async def async_get_consigne(self) -> dict:
        """Lit le message de consigne actif."""
        return await self._request("GET", "/api/v1/ha/consigne")

    async def async_set_consigne(self, message: str) -> dict:
        """Modifie le message de consigne affiché au livreur (scope ha:write)."""
        trimmed = str(message)[:MAX_CONSIGNE_LENGTH]
        return await self._request("POST", "/api/v1/ha/consigne", {"message": trimmed})
