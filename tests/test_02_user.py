import random

from framework.assertions import assert_error, assert_ok, assert_rejected
from framework.client import ApiClient


def mobile() -> str:
    return "138" + str(random.randint(10000000, 99999999))


def user_payload(unique: str) -> dict:
    return {
        "username": f"atuser{unique}",
        "nickname": f"autotest-{unique}",
        "password": "Test@12345",
        "email": f"atuser{unique}@example.com",
        "mobile": mobile(),
        "sex": 1,
    }


def test_user_crud_lifecycle(admin_client, unique):
    payload = user_payload(unique)
    user_id = assert_ok(
        admin_client.post("/admin-api/system/user/create", json=payload)
    )
    try:
        data = assert_ok(
            admin_client.get("/admin-api/system/user/get", params={"id": user_id})
        )
        assert data["username"] == payload["username"]
        assert data["nickname"] == payload["nickname"]

        payload["id"] = user_id
        payload["nickname"] = f"updated-{unique}"
        assert_ok(admin_client.put("/admin-api/system/user/update", json=payload))
        data = assert_ok(
            admin_client.get("/admin-api/system/user/get", params={"id": user_id})
        )
        assert data["nickname"] == payload["nickname"]

        assert_ok(
            admin_client.put(
                "/admin-api/system/user/update-status",
                json={"id": user_id, "status": 1},
            )
        )
        data = assert_ok(
            admin_client.get("/admin-api/system/user/get", params={"id": user_id})
        )
        assert data["status"] == 1

        assert_ok(
            admin_client.delete(
                "/admin-api/system/user/delete", params={"id": user_id}
            )
        )
        deleted = assert_ok(
            admin_client.get("/admin-api/system/user/get", params={"id": user_id})
        )
        assert deleted is None
    finally:
        admin_client.delete("/admin-api/system/user/delete", params={"id": user_id})


def test_user_create_validation(admin_client, unique):
    # 账号长度
    payload = user_payload(unique)
    payload["username"] = "ab"
    assert_error(admin_client.post("/admin-api/system/user/create", json=payload))

    # 邮箱格式
    payload = user_payload(unique)
    payload["email"] = "not-an-email"
    assert_error(admin_client.post("/admin-api/system/user/create", json=payload))

    # 密码长度
    payload = user_payload(unique)
    payload["password"] = "123"
    assert_error(admin_client.post("/admin-api/system/user/create", json=payload))

    # 账号重复
    payload = user_payload(unique)
    first_id = assert_ok(
        admin_client.post("/admin-api/system/user/create", json=payload)
    )
    try:
        second = user_payload(unique)
        second["username"] = payload["username"]
        second["mobile"] = mobile()
        second["email"] = f"second{unique}@example.com"
        assert_error(
            admin_client.post("/admin-api/system/user/create", json=second)
        )
    finally:
        admin_client.delete(
            "/admin-api/system/user/delete", params={"id": first_id}
        )


def test_user_page_filter(admin_client, unique):
    payload = user_payload(unique)
    user_id = assert_ok(
        admin_client.post("/admin-api/system/user/create", json=payload)
    )
    try:
        page = assert_ok(
            admin_client.get(
                "/admin-api/system/user/page",
                params={
                    "pageNo": 1,
                    "pageSize": 10,
                    "username": payload["username"],
                },
            )
        )
        assert page["total"] >= 1
        assert any(row["id"] == user_id for row in page["list"])
    finally:
        admin_client.delete(
            "/admin-api/system/user/delete", params={"id": user_id}
        )


def test_roleless_user_cannot_list_users(admin_client, unique):
    payload = user_payload(unique)
    user_id = assert_ok(
        admin_client.post("/admin-api/system/user/create", json=payload)
    )
    try:
        assert_ok(
            admin_client.put(
                "/admin-api/system/user/update-status",
                json={"id": user_id, "status": 0},
            )
        )
        client = ApiClient()
        assert_ok(client.login(payload["username"], payload["password"]))
        resp = client.get(
            "/admin-api/system/user/page",
            params={"pageNo": 1, "pageSize": 10},
        )
        assert_rejected(resp)
    finally:
        admin_client.delete(
            "/admin-api/system/user/delete", params={"id": user_id}
        )
