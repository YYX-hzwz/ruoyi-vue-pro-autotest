from framework.assertions import assert_error, assert_ok, assert_rejected
from framework.client import ApiClient
from framework.settings import SETTINGS


def test_admin_login_success():
    client = ApiClient()
    data = assert_ok(client.login(SETTINGS.admin_user, SETTINGS.admin_pass))
    assert data["userId"] == 1
    assert data["accessToken"]
    assert data["refreshToken"]


def test_login_with_wrong_password_fails():
    client = ApiClient()
    resp = client.post(
        "/admin-api/system/auth/login",
        json={"username": SETTINGS.admin_user, "password": "definitely-wrong"},
    )
    body = assert_error(resp)
    assert "密码" in body.get("msg", "") or "账号" in body.get("msg", "")


def test_login_with_missing_username_fails():
    client = ApiClient()
    resp = client.post(
        "/admin-api/system/auth/login",
        json={"password": SETTINGS.admin_pass},
    )
    assert_error(resp)


def test_permission_info(admin_client):
    data = assert_ok(admin_client.get("/admin-api/system/auth/get-permission-info"))
    assert data["user"]["id"] == 1
    assert isinstance(data["permissions"], list)
    assert isinstance(data["menus"], list)


def test_logout_invalidates_token():
    client = ApiClient()
    assert_ok(client.login(SETTINGS.admin_user, SETTINGS.admin_pass))
    assert_ok(client.post("/admin-api/system/auth/logout"))
    resp = client.get("/admin-api/system/auth/get-permission-info")
    assert_rejected(resp)


def test_refresh_token():
    client = ApiClient()
    data = assert_ok(client.login(SETTINGS.admin_user, SETTINGS.admin_pass))
    new_data = assert_ok(
        client.post(
            "/admin-api/system/auth/refresh-token",
            params={"refreshToken": data["refreshToken"]},
        )
    )
    assert new_data["accessToken"]
