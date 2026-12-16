# ruoyi-vue-pro 接口自动化测试

GitHub：https://github.com/YYX-hzwz/ruoyi-vue-pro-autotest

被测系统：[ruoyi-vue-pro](https://github.com/YunaiV/ruoyi-vue-pro)（芋道）`master-jdk17` 分支，版本 `2026.11-SNAPSHOT`。当前只启用默认的 `yudao-module-system` + `yudao-module-infra`，未启用 bpm/pay/mall/member 等业务模块。

## 环境

- Windows 10/11
- JDK 21（JetBrains Runtime 21.0.9）
- Maven 3.9.16
- MySQL 5.7（本机 3306）
- Redis（本机 6379）
- 服务端口：48080
- 测试运行：Python 3.14 + pytest 9.1.1 + requests 2.34.2 + pytest-html 4.2.0

## 测试范围

- 认证：登录、错误密码、缺少账号、令牌刷新、登出失效、权限信息。
- 系统管理：用户、角色、租户、部门、字典类型、字典数据。
- 基础设施：参数配置、API 访问日志、定时任务。
- 安全/隔离：无角色用户越权访问、跨租户 Token 访问。
- 并发：同名用户并发创建、同 code 角色并发创建。

暂不包含：bpm/pay/mall/crm/erp 等未启用模块、前端 UI、性能压测（下一阶段）。

## 运行

1. 启动被测服务：

```powershell
cd C:\Users\HP\ruoyi-vue-pro
java -jar yudao-server/target/yudao-server.jar --spring.profiles.active=local --server.port=48080
```

2. 安装依赖并运行：

```powershell
cd C:\Users\HP\ruoyi-vue-pro-autotest
python -m pip install -r requirements.txt
python -m pytest -q
```

3. HTML 报告：`reports/report.html`

## 当前结果

`18 passed, 3 xfailed`（2026-12-15，共 21 条）

- 18 条通过：认证、用户/角色/租户/部门/字典/配置、权限拒绝、租户隔离、基础设施分页。
- 3 条 xfail：并发创建同名用户、并发创建同 code 角色、删除租户后管理员仍可登录，对应 [docs/defects.md](docs/defects.md) 的 BUG-001 / BUG-002 / BUG-003。
- 测试用例设计见 [docs/test_cases.md](docs/test_cases.md)，测试方案见 [docs/test_plan.md](docs/test_plan.md)，测试报告见 [docs/test_report.md](docs/test_report.md)。

## 目录

```
framework/        测试客户端、配置、断言
tests/            自动化用例
docs/             测试方案、用例、缺陷、报告、面试问答
reports/          pytest-html 报告（gitignore）
conftest.py       登录、用户创建等 fixture
```

## 已知缺陷

- **BUG-001**：并发创建同名用户时，唯一性校验失效，出现重复账号与 500。
- **BUG-002**：并发创建同 code 角色时，出现重复角色 code 与 500。
- **BUG-003**：删除租户后，租户管理员在缓存有效期内仍可登录。

## 下一步

- 接入 Allure、JMeter、Jenkins。
- 启用 bpm/pay/mall 模块，补工作流、支付回调、订单/库存/优惠券。
- 第二个项目：`macrozheng/mall`（电商业务 + Redis/MQ/ES/Mongo）。
