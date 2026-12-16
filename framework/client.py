from __future__ import annotations

from typing import Any

import requests

from .settings import SETTINGS


class ApiClient:
    """Thin API client for ruoyi-vue-pro admin APIs."""

    def __init__(self, tenant_id: int | None = None, token: str | None = None):
        self.base_url = SETTINGS.base_url
        self.tenant_id = SETTINGS.tenant_id if tenant_id is None else tenant_id
        self.token = token
        self.session = requests.Session()

    def _headers(self, extra: dict[str, str] | None = None) -> dict[str, str]:
        headers = {
            "tenant-id": str(self.tenant_id),
            "Accept": "application/json",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        if extra:
            headers.update(extra)
        return headers

    def request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        url = path if path.startswith("http") else self.base_url + path
        headers = self._headers(kwargs.pop("headers", None))
        kwargs.setdefault("timeout", SETTINGS.timeout)
        return self.session.request(method, url, headers=headers, **kwargs)

    def get(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("DELETE", path, **kwargs)

    def login(self, username: str, password: str) -> requests.Response:
        resp = self.post(
            "/admin-api/system/auth/login",
            json={"username": username, "password": password},
        )
        try:
            body = resp.json()
        except ValueError:
            return resp
        if body.get("code") == 0:
            self.token = body["data"]["accessToken"]
        return resp
