import concurrent.futures
import random
import threading
import uuid

import pytest
import requests

from framework.assertions import assert_ok
from framework.settings import SETTINGS


def _login_token() -> str:
    resp = requests.post(
        SETTINGS.base_url + "/admin-api/system/auth/login",
        headers={"tenant-id": str(SETTINGS.tenant_id)},
        json={"username": SETTINGS.admin_user, "password": SETTINGS.admin_pass},
        timeout=15,
    )
    return resp.json()["data"]["accessToken"]


def _headers(token: str) -> dict:
    return {
        "tenant-id": str(SETTINGS.tenant_id),
        "Authorization": f"Bearer {token}",
    }


@pytest.mark.xfail(
    reason="BUG-001 并发创建同名用户：唯一性校验非原子，出现重复账号与 500",
    strict=False,
)
def test_concurrent_duplicate_username_should_not_create_duplicates(unique):
    token = _login_token()
    username = f"race{unique}"
    workers = 10
    barrier = threading.Barrier(workers)

    def create(i: int):
        barrier.wait()
        payload = {
            "username": username,
            "nickname": f"race-{i}",
            "password": "Test@12345",
            "email": f"race{unique}{i}@example.com",
            "mobile": "138" + str(random.randint(10000000, 99999999)),
            "sex": 1,
        }
        try:
            resp = requests.post(
                SETTINGS.base_url + "/admin-api/system/user/create",
                headers=_headers(token),
                json=payload,
                timeout=15,
            )
            return resp.status_code, resp.json()
        except Exception as exc:  # pragma: no cover - 诊断用
            return 0, {"code": -1, "msg": str(exc)}

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(create, range(workers)))

    page = requests.get(
        SETTINGS.base_url + "/admin-api/system/user/page",
        headers=_headers(token),
        params={"pageNo": 1, "pageSize": 100, "username": username},
        timeout=15,
    )
    rows = page.json().get("data", {}).get("list", [])
    try:
        codes = [body.get("code") for _, body in results]
        assert codes.count(0) == 1, f"应只有 1 个成功，实际成功 {codes.count(0)}，响应码={codes}"
        assert 500 not in codes, f"不应出现 500，实际={codes}"
        assert len(rows) == 1, f"用户名应唯一，实际 {len(rows)} 条"
    finally:
        for row in rows:
            requests.delete(
                SETTINGS.base_url + "/admin-api/system/user/delete",
                headers=_headers(token),
                params={"id": row["id"]},
                timeout=15,
            )


@pytest.mark.xfail(
    reason="BUG-002 并发创建同 code 角色：出现重复角色 code 与 500",
    strict=False,
)
def test_concurrent_duplicate_role_code_should_not_create_duplicates(unique):
    token = _login_token()
    code = f"atrole{unique}"
    workers = 10
    barrier = threading.Barrier(workers)

    def create(i: int):
        barrier.wait()
        payload = {
            "name": f"race-role-{unique}-{i}",
            "code": code,
            "sort": 1,
            "status": 0,
        }
        try:
            resp = requests.post(
                SETTINGS.base_url + "/admin-api/system/role/create",
                headers=_headers(token),
                json=payload,
                timeout=15,
            )
            return resp.status_code, resp.json()
        except Exception as exc:  # pragma: no cover
            return 0, {"code": -1, "msg": str(exc)}

    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(create, range(workers)))

    page = requests.get(
        SETTINGS.base_url + "/admin-api/system/role/page",
        headers=_headers(token),
        params={"pageNo": 1, "pageSize": 100, "code": code},
        timeout=15,
    )
    rows = page.json().get("data", {}).get("list", [])
    try:
        codes = [body.get("code") for _, body in results]
        assert codes.count(0) == 1, f"应只有 1 个成功，实际成功 {codes.count(0)}，响应码={codes}"
        assert 500 not in codes, f"不应出现 500，实际={codes}"
        assert len(rows) == 1, f"角色 code 应唯一，实际 {len(rows)} 条"
    finally:
        for row in rows:
            requests.delete(
                SETTINGS.base_url + "/admin-api/system/role/delete",
                headers=_headers(token),
                params={"id": row["id"]},
                timeout=15,
            )
