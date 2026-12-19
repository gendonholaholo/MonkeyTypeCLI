from typing import Any, Dict, Optional

import httpx
from pydantic import ValidationError

from monkeytyper_cli import __version__
from monkeytyper_cli.config.settings import settings

from .models import LeaderboardResponse, PersonalBestsResponse, UserStatsResponse

DEFAULT_TIMEOUT = httpx.Timeout(10.0, connect=5.0)


class ApiClientError(Exception):
    """Raised when the Monkeytype API request fails or returns invalid data."""


class APIClient:
    """Handles communication with the Monkeytype API."""

    def __init__(
        self,
        base_url: str = settings.api_base_url,
        api_key: Optional[str] = settings.monkeytype_ape_key,
    ):
        self.base_url = base_url
        self.api_key = api_key
        self._client: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Returns an httpx AsyncClient instance, creating it if necessary."""
        if self._client is None:
            headers = {
                "User-Agent": f"MonkeyTyper-CLI/{__version__}",
                "Accept": "application/json",
            }
            if self.api_key:
                headers["Authorization"] = f"ApeKey {self.api_key}"

            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers=headers,
                timeout=DEFAULT_TIMEOUT,
            )
        return self._client

    async def _request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        json_data: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Makes an async API request and handles common errors."""
        client = await self._get_client()
        try:
            response = await client.request(method, endpoint, params=params, json=json_data)
            response.raise_for_status()

            if not response.content:
                return {}

            try:
                return response.json()
            except ValueError as e:
                raise ApiClientError("Invalid JSON response from server.") from e

        except httpx.HTTPStatusError as e:
            message = f"HTTP {e.response.status_code} error from Monkeytype API."
            try:
                payload = e.response.json()
                if isinstance(payload, dict) and payload.get("message"):
                    message = f"{message} {payload['message']}"
            except ValueError:
                pass
            raise ApiClientError(message) from e
        except httpx.RequestError as e:
            raise ApiClientError(f"Request error while contacting Monkeytype API: {e}") from e

    async def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Performs an asynchronous GET request."""
        return await self._request("GET", endpoint, params=params)

    async def close(self) -> None:
        """Closes the underlying httpx AsyncClient."""
        if self._client:
            await self._client.aclose()
            self._client = None

    async def get_personal_bests(self) -> PersonalBestsResponse:
        """Fetches personal bests. Requires ApeKey."""
        endpoint = "/users/personalBests"
        if not self.api_key:
            raise ApiClientError("ApeKey is required to fetch personal bests.")
        try:
            raw_data = await self._request("GET", endpoint)
            return PersonalBestsResponse(**raw_data)
        except ValidationError as e:
            raise ApiClientError(f"Failed to parse personal bests response: {e}") from e

    async def get_user_stats(self) -> UserStatsResponse:
        """Fetches general user stats. Requires ApeKey."""
        endpoint = "/users/stats"
        if not self.api_key:
            raise ApiClientError("ApeKey is required to fetch user stats.")
        try:
            raw_data = await self._request("GET", endpoint)
            return UserStatsResponse(**raw_data)
        except ValidationError as e:
            raise ApiClientError(f"Failed to parse user stats response: {e}") from e

    async def get_leaderboard(self, mode: str, language: str) -> LeaderboardResponse:
        """Fetches public leaderboards."""
        # Monkeytype public leaderboard endpoint expects mode2 (e.g. time_60/words_25).
        # shortcut: use sensible defaults for CLI modes; expose more options when API params are expanded.
        mode2 = "60" if mode == "time" else "25"
        endpoint = "/leaderboards"
        params = {"language": language, "mode": mode, "mode2": mode2}
        try:
            raw_data = await self._request("GET", endpoint, params=params)
            return LeaderboardResponse(**raw_data)
        except ValidationError as e:
            raise ApiClientError(f"Failed to parse leaderboard response: {e}") from e
