import pytest

from framework.assertions import assert_ok, assert_rejected, json_body
from framework.client import ApiClient


def test_tenant_isolation(admin_client, unique):
    tenant_name = f"autotest-tenant-{unique}"
    tenant_admin = f"tadmin{unique}"
    password = "Test@12345"
    payload = {
        "name": tenant_name,
        "contactName": "autotest",
        "contactMobile": "15601691300",
        "status": 0,
        "websites": [],
        "packageId": 111,
        "expireTime": "2027-12-31 23:59:59",
        "accountCount": 10,
        "username": tenant_admin,
        "password": password,
    }
    tenant_id = assert_ok(
        admin_client.post("/admin-api/system/tenant/create", json=payload)
    )
    tenant_client = ApiClient(tenant_id=tenant_id)
    tenant_user_id = None
    tenant_admin_id = None
    try:
        login_data = assert_ok(tenant_client.login(tenant_admin, password))
        tenant_admin_id = login_data["userId"]

        user_payload = {
            "username": f"tuser{unique}",
            "nickname": f"tenant-user-{unique}",
            "password": "Test@12345",
            "email": f"tuser{unique}@example.com",
            "mobile": "137" + str(10000000 + int(unique[:7], 16) % 90000000),
            "sex": 1,
        }
        tenant_user_id = assert_ok(
            tenant_client.post("/admin-api/system/user/create", json=user_payload)
        )

        tenant_page = assert_ok(
            tenant_client.get(
                "/admin-api/system/user/page",
                params={"pageNo": 1, "pageSize": 100},
            )
        )
        tenant_names = {row["username"] for row in tenant_page["list"]}
        assert user_payload["username"] in tenant_names
        assert "admin" not in tenant_names

        admin_page = assert_ok(
            admin_client.get(
                "/admin-api/system/user/page",
                params={
                    "pageNo": 1,
                    "pageSize": 10,
                    "username": user_payload["username"],
                },
            )
        )
        assert admin_page["total"] == 0

        # 跨租户 Token：携带其他租户头，应被拒绝
        cross_tenant = ApiClient(tenant_id=tenant_id, token=admin_client.token)
        assert_rejected(
            cross_tenant.get(
                "/admin-api/system/user/page",
                params={"pageNo": 1, "pageSize": 5},
            )
        )
        cross_tenant_as_one = ApiClient(tenant_id=1, token=tenant_client.token)
        assert_rejected(
            cross_tenant_as_one.get(
                "/admin-api/system/user/page",
                params={"pageNo": 1, "pageSize": 5},
            )
        )
    finally:
        if tenant_user_id is not None:
            tenant_client.delete(
                "/admin-api/system/user/delete", params={"id": tenant_user_id}
            )
        if tenant_admin_id is not None:
            admin_client.delete(
                "/admin-api/system/user/delete",
                params={"id": tenant_admin_id},
                headers={"visit-tenant-id": str(tenant_id)},
            )
        admin_client.delete(
            "/admin-api/system/tenant/delete", params={"id": tenant_id}
        )


@pytest.mark.xfail(
    reason="BUG-003 删除租户后缓存未失效，租户管理员仍可登录",
    strict=False,
)
def test_deleted_tenant_admin_cannot_login(admin_client, unique):
    tenant_name = f"deleted-tenant-{unique}"
    tenant_admin = f"dadmin{unique}"
    password = "Test@12345"
    payload = {
        "name": tenant_name,
        "contactName": "autotest",
        "contactMobile": "15601691300",
        "status": 0,
        "websites": [],
        "packageId": 111,
        "expireTime": "2027-12-31 23:59:59",
        "accountCount": 5,
        "username": tenant_admin,
        "password": password,
    }
    tenant_id = assert_ok(
        admin_client.post("/admin-api/system/tenant/create", json=payload)
    )
    try:
        assert_ok(ApiClient(tenant_id=tenant_id).login(tenant_admin, password))
        assert_ok(admin_client.delete("/admin-api/system/tenant/delete", params={"id": tenant_id}))

        resp = ApiClient(tenant_id=tenant_id).login(tenant_admin, password)
        body = json_body(resp)
        assert body.get("code") != 0, f"删除租户后仍可登录: {body}"
    finally:
        # 用超级管理员的 visit-tenant-id 清理该租户管理员
        try:
            page = admin_client.get(
                "/admin-api/system/user/page",
                params={"pageNo": 1, "pageSize": 10, "username": tenant_admin},
                headers={"visit-tenant-id": str(tenant_id)},
            )
            if page.status_code == 200:
                rows = (page.json().get("data") or {}).get("list", [])
                for row in rows:
                    admin_client.delete(
                        "/admin-api/system/user/delete",
                        params={"id": row["id"]},
                        headers={"visit-tenant-id": str(tenant_id)},
                    )
        finally:
            admin_client.delete(
                "/admin-api/system/tenant/delete", params={"id": tenant_id}
            )
