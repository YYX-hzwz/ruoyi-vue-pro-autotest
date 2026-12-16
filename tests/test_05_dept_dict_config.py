from framework.assertions import assert_ok


def test_dept_crud_lifecycle(admin_client, unique):
    payload = {
        "name": f"测试部门-{unique}",
        "parentId": 0,
        "sort": 1,
        "status": 0,
    }
    dept_id = assert_ok(
        admin_client.post("/admin-api/system/dept/create", json=payload)
    )
    try:
        data = assert_ok(
            admin_client.get("/admin-api/system/dept/get", params={"id": dept_id})
        )
        assert data["name"] == payload["name"]
        assert data["parentId"] == 0

        payload["id"] = dept_id
        payload["name"] = f"测试部门更新-{unique}"
        payload["sort"] = 2
        assert_ok(admin_client.put("/admin-api/system/dept/update", json=payload))
        data = assert_ok(
            admin_client.get("/admin-api/system/dept/get", params={"id": dept_id})
        )
        assert data["name"] == payload["name"]
        assert data["sort"] == 2

        depts = assert_ok(admin_client.get("/admin-api/system/dept/list"))
        assert any(row["id"] == dept_id for row in depts)

        assert_ok(
            admin_client.delete("/admin-api/system/dept/delete", params={"id": dept_id})
        )
        depts = assert_ok(admin_client.get("/admin-api/system/dept/list"))
        assert not any(row["id"] == dept_id for row in depts)
    finally:
        admin_client.delete("/admin-api/system/dept/delete", params={"id": dept_id})


def test_dict_type_and_data_lifecycle(admin_client, unique):
    dict_type = f"atdict{unique}"
    type_payload = {
        "name": f"测试字典-{unique}",
        "type": dict_type,
        "status": 0,
        "remark": "autotest",
    }
    type_id = assert_ok(
        admin_client.post("/admin-api/system/dict-type/create", json=type_payload)
    )
    data_id = None
    try:
        data = assert_ok(
            admin_client.get(
                "/admin-api/system/dict-type/get", params={"id": type_id}
            )
        )
        assert data["type"] == dict_type

        type_payload["id"] = type_id
        type_payload["name"] = f"测试字典更新-{unique}"
        assert_ok(
            admin_client.put("/admin-api/system/dict-type/update", json=type_payload)
        )
        data = assert_ok(
            admin_client.get(
                "/admin-api/system/dict-type/get", params={"id": type_id}
            )
        )
        assert data["name"] == type_payload["name"]

        data_payload = {
            "sort": 1,
            "label": f"测试项-{unique}",
            "value": f"v{unique}",
            "dictType": dict_type,
            "status": 0,
        }
        data_id = assert_ok(
            admin_client.post("/admin-api/system/dict-data/create", json=data_payload)
        )
        data = assert_ok(
            admin_client.get(
                "/admin-api/system/dict-data/get", params={"id": data_id}
            )
        )
        assert data["label"] == data_payload["label"]
        assert data["dictType"] == dict_type

        page = assert_ok(
            admin_client.get(
                "/admin-api/system/dict-data/page",
                params={"pageNo": 1, "pageSize": 10, "dictType": dict_type},
            )
        )
        assert page["total"] >= 1
        assert any(row["id"] == data_id for row in page["list"])
    finally:
        if data_id is not None:
            admin_client.delete(
                "/admin-api/system/dict-data/delete", params={"id": data_id}
            )
        admin_client.delete(
            "/admin-api/system/dict-type/delete", params={"id": type_id}
        )


def test_config_crud_lifecycle(admin_client, unique):
    key = f"autotest.key.{unique}"
    payload = {
        "category": "biz",
        "name": f"测试参数-{unique}",
        "key": key,
        "value": "value-1",
        "visible": True,
    }
    config_id = assert_ok(
        admin_client.post("/admin-api/infra/config/create", json=payload)
    )
    try:
        data = assert_ok(
            admin_client.get(
                "/admin-api/infra/config/get", params={"id": config_id}
            )
        )
        assert data["key"] == key
        assert data["value"] == "value-1"

        payload["id"] = config_id
        payload["value"] = "value-2"
        assert_ok(admin_client.put("/admin-api/infra/config/update", json=payload))
        data = assert_ok(
            admin_client.get(
                "/admin-api/infra/config/get", params={"id": config_id}
            )
        )
        assert data["value"] == "value-2"

        value = assert_ok(
            admin_client.get(
                "/admin-api/infra/config/get-value-by-key", params={"key": key}
            )
        )
        assert value == "value-2"

        page = assert_ok(
            admin_client.get(
                "/admin-api/infra/config/page",
                params={"pageNo": 1, "pageSize": 10, "key": key},
            )
        )
        assert page["total"] >= 1
        assert any(row["id"] == config_id for row in page["list"])
    finally:
        admin_client.delete(
            "/admin-api/infra/config/delete", params={"id": config_id}
        )
