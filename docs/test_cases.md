# 测试用例清单

> 环境：ruoyi-vue-pro `master-jdk17`，默认 system + infra，端口 48080，租户 1，管理员 admin/admin123。
> 自动化：20 条 pytest 用例覆盖下列场景；未自动化的标记为“否（待执行）”。

| 编号 | 模块 | 用例标题 | 前置/步骤 | 预期 | 优先级 | 自动化 |
|---|---|---|---|---|---|---|
| AUTH-01 | 认证 | 管理员登录成功 | 正确账号密码，tenant-id=1 | code=0，返回 accessToken/refreshToken/userId | P0 | 是 |
| AUTH-02 | 认证 | 密码错误登录失败 | 正确账号 + 错误密码 | code≠0，提示账号或密码不正确 | P0 | 是 |
| AUTH-03 | 认证 | 缺少账号登录失败 | 仅传 password | code≠0，参数校验失败 | P0 | 是 |
| AUTH-04 | 认证 | 获取当前用户权限信息 | 已登录 | code=0，返回 user/roles/permissions/menus | P0 | 是 |
| AUTH-05 | 认证 | 登出后 Token 失效 | 登录后调用 logout，再访问权限接口 | 返回 401/403 | P0 | 是 |
| AUTH-06 | 认证 | 刷新 Token | 登录后使用 refreshToken | code=0，返回新 accessToken | P1 | 是 |
| AUTH-07 | 认证 | 无 Token 访问受保护接口 | 不带 Authorization 访问用户列表 | 返回 401 | P0 | 是 |
| AUTH-08 | 认证 | 错误 tenant-id 登录 | 用不存在的 tenant-id 登录 | code≠0 | P1 | 否（待执行） |
| USER-01 | 用户 | 创建用户成功 | 唯一账号/手机号/邮箱，密码合规 | code=0，返回用户 id | P0 | 是 |
| USER-02 | 用户 | 查询用户详情 | 已创建用户 | code=0，字段与创建一致 | P0 | 是 |
| USER-03 | 用户 | 修改用户昵称 | 带 id 更新 nickname | code=0，再次查询已更新 | P0 | 是 |
| USER-04 | 用户 | 禁用/启用用户 | update-status 0/1 | code=0，状态正确 | P0 | 是 |
| USER-05 | 用户 | 删除用户 | 删除已创建用户 | code=0 | P0 | 是 |
| USER-06 | 用户 | 删除后查询 | 删除后再 get | 返回 null 或不存在错误 | P1 | 是 |
| USER-07 | 用户 | 按用户名分页过滤 | pageNo/pageSize/username | total≥1，列表包含该用户 | P1 | 是 |
| USER-08 | 用户 | 账号长度校验 | username=2 位 | code≠0 | P1 | 是 |
| USER-09 | 用户 | 邮箱格式校验 | email=not-an-email | code≠0 | P1 | 是 |
| USER-10 | 用户 | 密码长度校验 | password=123 | code≠0 | P1 | 是 |
| USER-11 | 用户 | 重复账号校验 | 连续创建同 username | 第二次 code≠0 | P0 | 是 |
| USER-12 | 用户 | 重复手机号校验 | 连续创建同 mobile | 第二次 code≠0 | P1 | 否（待执行） |
| USER-13 | 用户 | 无角色用户越权 | 新建无角色用户登录后查用户列表 | 返回 403 | P0 | 是 |
| USER-14 | 用户 | 跨租户访问拒绝 | 租户 1 Token + 租户 2 头 | 返回 403 | P0 | 是 |
| USER-15 | 用户 | 账号字符集校验 | username 含下划线/中文 | code≠0 | P2 | 否（待执行） |
| USER-16 | 用户 | 分页空结果 | 查询不存在的用户名 | total=0，list 为空 | P2 | 否（待执行） |
| ROLE-01 | 角色 | 创建角色 | 唯一 code，name/sort/status | code=0，返回角色 id | P0 | 是 |
| ROLE-02 | 角色 | 查询角色详情 | 已创建角色 | code=0，字段一致 | P0 | 是 |
| ROLE-03 | 角色 | 修改角色 | 更新 name/sort/status | code=0，再次查询已更新 | P0 | 是 |
| ROLE-04 | 角色 | 按名称分页过滤 | pageNo/pageSize/name | total≥1，包含该角色 | P1 | 是 |
| ROLE-05 | 角色 | 删除角色 | 删除已创建角色 | code=0 | P0 | 是 |
| ROLE-06 | 角色 | 删除后查询 | 删除后再 get | 返回 null 或不存在错误 | P1 | 是 |
| ROLE-07 | 角色 | 重复 code 校验 | 连续创建同 code | 第二次 code≠0 | P0 | 是 |
| ROLE-08 | 角色 | 并发创建同 code | 10 线程同时创建同 code | 仅 1 个成功、无 500、仅 1 条数据 | P0 | 是（xfail BUG-002） |
| ROLE-09 | 角色 | 空名称校验 | name 为空 | code≠0 | P2 | 否（待执行） |
| TENANT-01 | 租户 | 创建租户 | 唯一名称/管理员账号，套餐 111 | code=0，返回租户 id | P0 | 是 |
| TENANT-02 | 租户 | 租户管理员登录 | 新租户管理员 + tenant-id | code=0，返回 Token | P0 | 是 |
| TENANT-03 | 租户 | 租户内创建用户 | 租户管理员创建用户 | code=0 | P0 | 是 |
| TENANT-04 | 租户 | 租户数据隔离 | 租户 2 列表 vs 租户 1 列表 | 各只看本租户数据 | P0 | 是 |
| TENANT-05 | 租户 | 跨租户 Token 拒绝 | 租户 1 Token + 租户 2 头 | 返回 403 | P0 | 是 |
| TENANT-06 | 租户 | 删除租户 | 删除新建租户 | code=0 | P1 | 是 |
| TENANT-07 | 租户 | 租户分页/详情 | 管理员查租户 page/get | code=0，字段正确 | P1 | 否（待执行） |
| TENANT-08 | 租户 | 删除租户后管理员不可登录 | 创建租户→登录→删除租户→再登录 | 返回租户不存在/已停用 | P0 | 是（xfail BUG-003） |
| DEPT-01 | 部门 | 创建部门 | 唯一名称，parentId=0 | code=0，返回部门 id | P0 | 是 |
| DEPT-02 | 部门 | 查询部门详情 | 已创建部门 | code=0，字段一致 | P0 | 是 |
| DEPT-03 | 部门 | 部门列表 | 查询部门列表 | 包含新建部门 | P1 | 是 |
| DEPT-04 | 部门 | 修改部门 | 更新名称/排序 | code=0，查询已更新 | P1 | 是 |
| DEPT-05 | 部门 | 删除部门 | 删除已创建部门 | code=0，列表不再包含 | P1 | 是 |
| DEPT-06 | 部门 | 部门名称/排序校验 | name 为空或 sort 为空 | code≠0 | P2 | 否（待执行） |
| DICT-01 | 字典 | 创建字典类型 | 唯一 type | code=0，返回 id | P0 | 是 |
| DICT-02 | 字典 | 查询字典类型 | 已创建类型 | code=0，type 一致 | P0 | 是 |
| DICT-03 | 字典 | 修改字典类型 | 更新 name | code=0，查询已更新 | P1 | 是 |
| DICT-04 | 字典 | 删除字典类型 | 删除已创建类型 | code=0 | P1 | 是 |
| DICT-05 | 字典 | 创建字典数据 | 绑定 dictType | code=0，返回 id | P0 | 是 |
| DICT-06 | 字典 | 查询字典数据 | 已创建数据 | code=0，字段一致 | P0 | 是 |
| DICT-07 | 字典 | 按 dictType 分页 | pageNo/pageSize/dictType | total≥1，包含该数据 | P1 | 是 |
| DICT-08 | 字典 | 删除字典数据 | 删除已创建数据 | code=0 | P1 | 是 |
| DICT-09 | 字典 | 重复字典类型校验 | 连续创建同 type | 第二次 code≠0 | P2 | 否（待执行） |
| CFG-01 | 配置 | 创建参数 | 唯一 key，visible=true | code=0，返回 id | P0 | 是 |
| CFG-02 | 配置 | 查询参数 | 已创建参数 | code=0，value 一致 | P0 | 是 |
| CFG-03 | 配置 | 修改参数 | 更新 value | code=0，再次查询已更新 | P1 | 是 |
| CFG-04 | 配置 | 按 key 取值 | 调用 get-value-by-key | 返回最新 value | P1 | 是 |
| CFG-05 | 配置 | 参数分页 | pageNo/pageSize/key | total≥1，包含该参数 | P1 | 是 |
| CFG-06 | 配置 | 删除参数 | 删除已创建参数 | code=0 | P1 | 是 |
| INFRA-01 | 基础设施 | API 访问日志分页 | 调用接口后查询 | code=0，含 list/total | P1 | 是 |
| INFRA-02 | 基础设施 | 定时任务分页 | 查询 job page | code=0，含 list/total | P2 | 是 |
| INFRA-03 | 基础设施 | 登录日志分页 | 登录后查询 login-log page | code=0，含登录记录 | P2 | 否（待执行） |
| CONC-01 | 并发 | 并发同名用户 | 10 线程同 username | 仅 1 个成功、无 500、仅 1 条 | P0 | 是（xfail BUG-001） |
| CONC-02 | 并发 | 并发同 code 角色 | 10 线程同 code | 仅 1 个成功、无 500、仅 1 条 | P0 | 是（xfail BUG-002） |
