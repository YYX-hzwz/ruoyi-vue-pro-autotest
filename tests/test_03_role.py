from framework.assertions import assert_error, assert_ok


def test_role_crud_lifecycle(admin_client, unique):
    payload = {
        "name": f"角色-{unique}",
        "code": f"atrole{unique}",
        "sort": 1,
        "status": 0,
    }
    role_id = assert_ok(
        admin_client.post("/admin-api/system/role/create", json=payload)
    )
    try:
        data = assert_ok(
            admin_client.get("/admin-api/system/role/get", params={"id": role_id})
        )
        assert data["name"] == payload["name"]
        assert data["code"] == payload["code"]

        update = {
            "id": role_id,
            "name": f"角色更新-{unique}",
            "code": payload["code"],
            "sort": 2,
            "status": 1,
        }
        assert_ok(admin_client.put("/admin-api/system/role/update", json=update))
        data = assert_ok(
            admin_client.get("/admin-api/system/role/get", params={"id": role_id})
        )
        assert data["name"] == update["name"]
        assert data["sort"] == 2
        assert data["status"] == 1

        page = assert_ok(
            admin_client.get(
                "/admin-api/system/role/page",
                params={"pageNo": 1, "pageSize": 10, "name": update["name"]},
            )
        )
        assert page["total"] >= 1
        assert any(row["id"] == role_id for row in page["list"])

        assert_ok(
            admin_client.delete("/admin-api/system/role/delete", params={"id": role_id})
        )
        deleted = assert_ok(
            admin_client.get("/admin-api/system/role/get", params={"id": role_id})
        )
        assert deleted is None
    finally:
        admin_client.delete("/admin-api/system/role/delete", params={"id": role_id})


def test_duplicate_role_code_fails(admin_client, unique):
    payload = {
        "name": f"角色-{unique}",
        "code": f"atrole{unique}",
        "sort": 1,
        "status": 0,
    }
    role_id = assert_ok(
        admin_client.post("/admin-api/system/role/create", json=payload)
    )
    try:
        duplicate = dict(payload)
        duplicate["name"] = f"角色2-{unique}"
        assert_error(
            admin_client.post("/admin-api/system/role/create", json=duplicate)
        )
    finally:
        admin_client.delete("/admin-api/system/role/delete", params={"id": role_id})
