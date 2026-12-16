from __future__ import annotations

import random
import uuid

import pytest

from framework.assertions import assert_ok
from framework.client import ApiClient
from framework.settings import SETTINGS


@pytest.fixture(scope="session")
def admin_client() -> ApiClient:
    client = ApiClient()
    assert_ok(client.login(SETTINGS.admin_user, SETTINGS.admin_pass))
    return client


@pytest.fixture
def unique() -> str:
    return uuid.uuid4().hex[:8]


def random_mobile() -> str:
    return "138" + str(random.randint(10000000, 99999999))


@pytest.fixture
def create_user(admin_client: ApiClient):
    created: list[int] = []

    def _create(prefix: str = "atuser") -> tuple[int, dict]:
        suffix = uuid.uuid4().hex[:8]
        payload = {
            "username": f"{prefix}{suffix}",
            "nickname": f"autotest-{suffix}",
            "password": "Test@12345",
            "email": f"{prefix}{suffix}@example.com",
            "mobile": random_mobile(),
            "sex": 1,
        }
        user_id = assert_ok(
            admin_client.post("/admin-api/system/user/create", json=payload)
        )
        created.append(user_id)
        return user_id, payload

    yield _create

    for user_id in created:
        admin_client.delete("/admin-api/system/user/delete", params={"id": user_id})
