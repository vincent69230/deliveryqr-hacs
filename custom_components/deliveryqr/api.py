"""Client API v1 DeliveryQR (préprod)."""

from __future__ import annotations

import logging

import aiohttp

from .const import DEFAULT_BASE_URL

_LOGGER = logging.getLogger(__name__)


class DeliveryQrApiError(Exception):
    """Erreur API DeliveryQR."""


class DeliveryQrAuthError(DeliveryQrApiError):
    """Clé invalide ou révoquée (401)."""


class DeliveryQrApi:
    """Client minimal pour /api/v1/ha/*."""

    def __init__(self, api_key: str, base_url: str, session: aiohttp.ClientSession) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._session = session

    async def _get(self, path: str) -> dict:
        url = f"{self._base_url}{path}"
        headers = {"Authorization": f"Bearer {self._api_key}"}
        try:
            async with self._session.get(url, headers=headers, timeout=15) as resp:
                if resp.status == 401:
                    raise DeliveryQrAuthError("Clé API invalide ou révoquée")
                if resp.status == 429:
                    raise DeliveryQrApiError("Rate limit dépassé (60 req/min)")
                if resp.status >= 400:
                    raise DeliveryQrApiError(f"HTTP {resp.status} sur {path}")
                return await resp.json()
        except aiohttp.ClientError as err:
            raise DeliveryQrApiError(f"Erreur réseau: {err}") from err

    async def async_check(self) -> dict:
        """Vérifie la clé via GET /api/v1/ha/me."""
        return await self._get("/api/v1/ha/me")

    async def async_get_daily_status(self) -> dict:
        return await self._get("/api/v1/ha/daily-status")

    async def async_get_scan_events(self, limit: int = 20) -> dict:
        return await self._get(f"/api/v1/ha/scan-events?limit={limit}")
