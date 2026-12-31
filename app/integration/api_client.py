
import httpx
from typing import Optional


class APIClient:
    """
    Reusable asynchronous HTTP API client.
    """

    def __init__(
        self,
        base_url: str,
        api_key: Optional[str] = None,
        timeout: float = 20.0
    ):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    def _get_headers(self):
        headers = {
            "Accept": "application/json"
        }

        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        return headers

    async def get(self, endpoint: str, params=None):
        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        async with httpx.AsyncClient(
            timeout=self.timeout
        ) as client:

            response = await client.get(
                url,
                headers=self._get_headers(),
                params=params
            )

            response.raise_for_status()
            return response.json()

    async def post(self, endpoint: str, data: dict):
        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        async with httpx.AsyncClient(
            timeout=self.timeout
        ) as client:

            response = await client.post(
                url,
                headers=self._get_headers(),
                json=data
            )

            response.raise_for_status()
            return response.json()
