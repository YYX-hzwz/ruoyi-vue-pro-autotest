from framework.assertions import assert_ok


def test_api_access_log_page(admin_client):
    page = assert_ok(
        admin_client.get(
            "/admin-api/infra/api-access-log/page",
            params={"pageNo": 1, "pageSize": 5},
        )
    )
    assert "list" in page
    assert "total" in page


def test_job_page(admin_client):
    page = assert_ok(
        admin_client.get(
            "/admin-api/infra/job/page",
            params={"pageNo": 1, "pageSize": 5},
        )
    )
    assert "list" in page
    assert "total" in page
