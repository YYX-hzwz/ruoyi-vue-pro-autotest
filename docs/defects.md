# 缺陷记录

环境：ruoyi-vue-pro `master-jdk17`，默认 system + infra，JDK 21，MySQL 5.7，Redis 6379。

## BUG-001 并发创建同名用户产生重复账号并返回 500

| 项 | 内容 |
|---|---|
| 级别 | 高 |
| 模块 | 系统管理 / 用户 |
| 状态 | open |
| 复现用例 | `tests/test_07_concurrency.py::test_concurrent_duplicate_username_should_not_create_duplicates`（xfail） |

**复现步骤**

1. 管理员登录租户 1。
2. 10 个线程使用同一个 `username`、不同 `nickname/email/mobile`，同时调用 `POST /admin-api/system/user/create`。
3. 查询 `/admin-api/system/user/page?username=<username>`。

**期望**：只有 1 个请求成功，其余返回“账号已存在”之类的业务错误；数据库中 1 条记录。

**实际**：多个请求成功（实测 8 个并发时 5 个成功），数据库出现多条同名用户；部分请求返回 HTTP 200 + `code=500`、`msg=系统异常`。

**根因分析**

- `system_users` 表的 `idx_username` 是普通索引（`Non_unique=1`），不是唯一索引；`mobile/email` 同样没有唯一约束。
- 创建逻辑是先 `getUserByUsername` 校验、再插入，检查和插入不是原子操作，并发时多个请求同时通过校验。
- 部分请求触发数据库约束/其它异常，被全局异常处理成 500。

**影响**：同一租户可存在多个同名账号，登录/权限/审计无法唯一定位用户；并发时出现 500，影响可用性。

**建议修复**：在数据库层增加 `(tenant_id, username)` 唯一约束（按软删除方案处理 `deleted`），捕获 `DuplicateKeyException` 返回明确业务错误；或在服务层用分布式锁/幂等键串行化创建。

## BUG-002 并发创建同 code 角色产生重复角色 code 并返回 500

| 项 | 内容 |
|---|---|
| 级别 | 中 |
| 模块 | 系统管理 / 角色 |
| 状态 | open |
| 复现用例 | `tests/test_07_concurrency.py::test_concurrent_duplicate_role_code_should_not_create_duplicates`（xfail） |

**复现步骤**

1. 管理员登录租户 1。
2. 10 个线程使用同一个 `code`、不同 `name`，同时调用 `POST /admin-api/system/role/create`。
3. 查询 `/admin-api/system/role/page?code=<code>`。

**期望**：只有 1 个请求成功，其余返回角色 code 已存在的业务错误；数据库中 1 条记录。

**实际**：多个请求成功（实测 8 个并发时 7 个成功），数据库出现多条同 code 角色；1 个请求返回 `code=500 系统异常`。

**根因分析**

- `system_role` 表只有主键索引，`code` 没有唯一约束。
- 服务层先查 code 再插入，存在并发竞态。

**影响**：角色 code 是权限判断的标识，重复 code 会导致权限配置歧义；并发时出现 500。

**建议修复**：在数据库层为 `(tenant_id, code)` 增加唯一约束并处理重复异常；或加分布式锁/幂等控制。

## BUG-003 删除租户后，租户管理员在缓存有效期内仍可登录

| 项 | 内容 |
|---|---|
| 级别 | 高 |
| 模块 | 系统管理 / 租户 |
| 状态 | open |
| 复现用例 | `tests/test_04_tenant.py::test_deleted_tenant_admin_cannot_login`（xfail） |

**复现步骤**

1. 管理员创建租户，并登录一次该租户的管理员（让租户信息进入缓存）。
2. 管理员删除该租户。
3. 立即用原租户管理员账号 + 已删除的 `tenant-id` 登录。

**期望**：返回“租户不存在/已停用”，不能登录。

**实际**：删除接口返回成功，但原管理员仍能登录成功（实测 `code=0`，返回 userId）。

**根因分析**

- 租户信息有 Redis 缓存（`spring.cache` TTL 1h）；删除租户后未失效对应缓存，登录时读到旧租户。
- 删除租户只软删除 `system_tenant`，未禁用/删除该租户下的 `system_users`；用户记录仍为 `deleted=0`。

**影响**：被删除的租户在缓存有效期内仍可登录/访问系统，数据隔离和租户生命周期管理失效。

**建议修复**：删除租户时清除租户缓存；同时禁用/删除租户下用户并清理其 Token；登录时校验租户 `deleted/status`。
