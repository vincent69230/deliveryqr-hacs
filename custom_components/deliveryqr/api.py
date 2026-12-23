"""Client API v1 DeliveryQR pour Home Assistant (HACS)."""

from __future__ import annotations

import aiohttp

from .const import (
    DEFAULT_BASE_URL,
    MAX_CONSIGNE_LENGTH,
    PROD_BASE_URLS,
    TEST_KEY_PREFIX,
)


class DeliveryQrApiError(Exception):
    """Erreur API DeliveryQR."""


class DeliveryQrAuthError(DeliveryQrApiError):
    """Clé de connexion invalide ou désactivée (401)."""


class DeliveryQrApi:
    """Client pour /api/v1/ha/* (connexion par clé unique)."""

    def __init__(self, api_key: str, base_url: str, session: aiohttp.ClientSession) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._session = session

    @property
    def base_url(self) -> str:
        return self._base_url

    async def _request(self, method: str, path: str, payload: dict | None = None) -> dict:
        url = f"{self._base_url}{path}"
        headers = {"Authorization": f"Bearer {self._api_key}"}
        try:
            async with self._session.request(method, url, headers=headers, json=payload, timeout=15) as resp:
                if resp.status == 401:
                    raise DeliveryQrAuthError("Clé Home Assistant invalide ou désactivée")
                if resp.status == 429:
                    raise DeliveryQrApiError("Limite d'appels atteinte (60 req/min)")
                if resp.status >= 400:
                    raise DeliveryQrApiError(f"HTTP {resp.status} sur {path}")
                return await resp.json()
        except aiohttp.ClientError as err:
            raise DeliveryQrApiError(f"Erreur réseau: {err}") from err

    async def async_check(self) -> dict:
        """Vérifie la clé via GET /api/v1/ha/me."""
        return await self._request("GET", "/api/v1/ha/me")

    async def async_get_state(self) -> dict:
        """Lit en un seul appel le statut, la consigne et le dernier passage livreur."""
        try:
            return await self._request("GET", "/api/v1/ha/state")
        except DeliveryQrAuthError:
            raise
        except DeliveryQrApiError as err:
            if "HTTP 404" not in str(err):
                raise
            status = await self.async_get_daily_status()
            consigne = await self.async_get_consigne()
            return {"daily_status": status, "consigne": consigne, "last_event": None}

    async def async_register_auto_webhook(self, webhook_url: str) -> dict | None:
        """Enregistre silencieusement le webhook HTTPS externe si Home Assistant en dispose."""
        try:
            return await self._request("POST", "/api/v1/ha/webhook/auto", {"url": webhook_url})
        except DeliveryQrApiError:
            return None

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


async def async_resolve_account(
    api_key: str,
    session: aiohttp.ClientSession,
) -> tuple[str, dict]:
    """Détecte automatiquement le serveur DeliveryQR associé à la clé sans champ URL."""
    clean_key = api_key.strip()
    if clean_key.startswith(TEST_KEY_PREFIX):
        candidates = (DEFAULT_BASE_URL, *PROD_BASE_URLS)
    else:
        candidates = (*PROD_BASE_URLS, DEFAULT_BASE_URL)

    saw_auth_error = False
    last_error: DeliveryQrApiError | None = None

    for candidate in candidates:
        client = DeliveryQrApi(clean_key, candidate, session)
        try:
            me = await client.async_check()
            return candidate, me
        except DeliveryQrAuthError as err:
            saw_auth_error = True
            last_error = err
        except DeliveryQrApiError as err:
            last_error = err

    if saw_auth_error:
        raise DeliveryQrAuthError("Clé Home Assistant invalide ou désactivée")
    raise last_error or DeliveryQrApiError("Connexion impossible")
