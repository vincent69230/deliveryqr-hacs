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

    async def _request(self, method: str, path: str, payload: dict | None = None) -> dict:
        url = f"{self._base_url}{path}"
        headers = {"Authorization": f"Bearer {self._api_key}"}
        try:
            async with self._session.request(method, url, headers=headers, json=payload, timeout=15) as resp:
                if resp.status == 401:
                    raise DeliveryQrAuthError("Clé API invalide ou révoquée")
                if resp.status == 429:
                    raise DeliveryQrApiError("Rate limit dépassé (60 req/min)")
                if resp.status >= 400:
                    raise DeliveryQrApiError(f"HTTP {resp.status} sur {path}")
                return await resp.json()
        except aiohttp.ClientError as err:
            raise DeliveryQrApiError(f"Erreur réseau: {err}") from err

    async def _post(self, path: str, payload: dict) -> dict:
        return await self._request("POST", path, payload)

    async def _delete(self, path: str) -> dict:
        return await self._request("DELETE", path)

    async def async_set_daily_status(self, status: str) -> dict:
        """Écrit le statut du jour (scope ha:write)."""
        return await self._post("/api/v1/ha/daily-status", {"daily_status": status})

    async def async_set_daily_message(self, message: str) -> dict:
        """Écrit le message court du jour affiché au livreur (max 60 car., scope ha:write)."""
        return await self._post("/api/v1/ha/daily-status", {"custom_label": message.strip()[:60]})

    async def async_list_webhooks(self) -> dict:
        return await self._get("/api/v1/ha/webhooks")

    async def async_create_webhook(self, url: str) -> dict:
        """Crée un webhook HA. Le secret n’est renvoyé qu’à la création."""
        return await self._post("/api/v1/ha/webhooks", {"url": url})

    async def async_delete_webhook(self, webhook_id: int) -> dict:
        return await self._delete(f"/api/v1/ha/webhooks/{webhook_id}")
